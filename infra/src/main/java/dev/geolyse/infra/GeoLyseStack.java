package dev.geolyse.infra;

import dev.geolyse.infra.config.GeoLyseConfig;
import dev.geolyse.infra.constructs.BackendConstruct;
import dev.geolyse.infra.constructs.ContainerImagesConstruct;
import dev.geolyse.infra.constructs.DatabaseConnection;
import dev.geolyse.infra.constructs.DatabaseConstruct;
import dev.geolyse.infra.constructs.FrontendConstruct;
import dev.geolyse.infra.constructs.LoadBalancerConstruct;
import dev.geolyse.infra.constructs.NetworkConstruct;
import dev.geolyse.infra.constructs.PrefectConstruct;
import dev.geolyse.infra.constructs.SesConstruct;
import software.amazon.awscdk.CfnOutput;
import software.amazon.awscdk.Stack;
import software.amazon.awscdk.StackProps;
import software.amazon.awscdk.services.secretsmanager.ISecret;
import software.constructs.Construct;

public class GeoLyseStack extends Stack {
    public GeoLyseStack(final Construct scope, final String id) {
        this(scope, id, null);
    }

    public GeoLyseStack(final Construct scope, final String id, final StackProps props) {
        this(scope, id, props, GeoLyseConfig.load());
    }

    GeoLyseStack(
            final Construct scope,
            final String id,
            final StackProps props,
            final GeoLyseConfig config) {
        super(scope, id, props);

        NetworkConstruct network = new NetworkConstruct(this, "Network");
        ContainerImagesConstruct images = new ContainerImagesConstruct(this, "ContainerImages", config);
        DatabaseConstruct database = new DatabaseConstruct(this, "Database",
                new DatabaseConstruct.DatabaseConstructProps(
                        network.vpc(),
                        network.databaseSubnets(),
                        config));

        ISecret authJwtSecret = software.amazon.awscdk.services.secretsmanager.Secret.fromSecretCompleteArn(
                this, "AuthJwtSecret", config.authJwtSecretArn());
        ISecret geminiApiKeySecret = config.geminiEnabled()
                ? software.amazon.awscdk.services.secretsmanager.Secret.fromSecretCompleteArn(
                        this, "GeminiApiKeySecret", config.geminiApiKeySecretArn())
                : null;
        DatabaseConnection managedApplicationDatabase = database.managedApplicationConnection(
                config.managedDatabaseSslMode());
        DatabaseConnection prefectDatabase = database.prefectConnection(config.managedDatabaseSslMode());
        DatabaseConnection applicationDatabase = resolveApplicationDatabase(config, managedApplicationDatabase);

        PrefectConstruct prefect = new PrefectConstruct(this, "Prefect",
                new PrefectConstruct.PrefectConstructProps(
                        network.cluster(),
                        network.vpc(),
                        network.publicSubnets(),
                        images.applicationImage(),
                        managedApplicationDatabase,
                        prefectDatabase,
                        applicationDatabase,
                        geminiApiKeySecret,
                        config));

        SesConstruct ses = config.emailNotificationsEnabled()
                ? new SesConstruct(this, "Ses", config)
                : null;
        if (ses != null) {
            ses.grantSendEmail(prefect.workerTaskDefinition());
        }

        BackendConstruct backend = new BackendConstruct(this, "Backend",
                new BackendConstruct.BackendConstructProps(
                        network.cluster(),
                        network.vpc(),
                        network.publicSubnets(),
                        images.applicationImage(),
                        applicationDatabase,
                        authJwtSecret,
                        geminiApiKeySecret,
                        prefect.apiUrl(),
                        config));

        FrontendConstruct frontend = new FrontendConstruct(this, "Frontend",
                new FrontendConstruct.FrontendConstructProps(
                        network.cluster(),
                        network.vpc(),
                        network.publicSubnets(),
                        images.frontendImage(),
                        config));

        if (!config.usesExternalApplicationDatabase()) {
            database.allowDatabaseAccessFrom(backend.securityGroup(), "FastAPI to managed app DB");
            database.allowDatabaseAccessFrom(prefect.workerSecurityGroup(), "Worker to managed app DB");
        }
        database.allowDatabaseAccessFrom(prefect.serverSecurityGroup(), "Prefect Server to Prefect DB");
        prefect.allowApiFrom(backend.securityGroup(), "FastAPI to Prefect API");
        prefect.allowApiFrom(prefect.workerSecurityGroup(), "Worker to Prefect API");

        backend.service().getNode().addDependency(prefect.serverService());
        frontend.service().getNode().addDependency(backend.service());

        LoadBalancerConstruct loadBalancer = new LoadBalancerConstruct(this, "LoadBalancer",
                new LoadBalancerConstruct.LoadBalancerConstructProps(
                        network.vpc(),
                        network.publicSubnets(),
                        backend,
                        frontend,
                        config));

        addOutputs(config, network, database, prefect, backend, loadBalancer);
    }

    private DatabaseConnection resolveApplicationDatabase(
            GeoLyseConfig config, DatabaseConnection managedApplicationDatabase) {
        if (!config.usesExternalApplicationDatabase()) {
            return managedApplicationDatabase;
        }
        ISecret externalDatabaseSecret = software.amazon.awscdk.services.secretsmanager.Secret.fromSecretCompleteArn(
                this, "ExternalApplicationDatabaseSecret", config.externalDatabaseSecretArn());
        return new DatabaseConnection(
                config.externalDatabaseHost(),
                config.externalDatabasePort(),
                config.externalDatabaseName(),
                config.externalDatabaseUsername(),
                config.externalDatabaseSslMode(),
                externalDatabaseSecret);
    }

    private void addOutputs(
            GeoLyseConfig config,
            NetworkConstruct network,
            DatabaseConstruct database,
            PrefectConstruct prefect,
            BackendConstruct backend,
            LoadBalancerConstruct loadBalancer) {
        String publicUrl = config.httpsEnabled()
                ? "https://" + config.httpsDomainName()
                : "http://" + loadBalancer.dnsName();
        CfnOutput.Builder.create(this, "FrontendUrl")
                .value(publicUrl)
                .description("Public GEOlyse frontend URL")
                .build();
        CfnOutput.Builder.create(this, "ApiUrl")
                .value(publicUrl)
                .description("Public API base URL routed through the shared ALB")
                .build();
        CfnOutput.Builder.create(this, "LoadBalancerDnsName")
                .value(loadBalancer.dnsName())
                .description("Raw ALB DNS name for diagnostics and external DNS configuration")
                .build();
        CfnOutput.Builder.create(this, "PrefectInternalApiUrl")
                .value(prefect.apiUrl())
                .description("Internal Prefect API URL for ECS services")
                .build();
        CfnOutput.Builder.create(this, "DatabaseEndpoint")
                .value(database.endpointAddress())
                .description("Managed RDS endpoint used by Prefect; do not expose credentials in stack outputs")
                .build();
        CfnOutput.Builder.create(this, "ServicesEnabled")
                .value(Boolean.toString(config.servicesEnabled()))
                .description("true means long-running ECS services use their configured desired counts")
                .build();
        CfnOutput.Builder.create(this, "ClusterName")
                .value(network.cluster().getClusterName())
                .description("ECS cluster for one-off init and migration tasks")
                .build();
        CfnOutput.Builder.create(this, "PublicSubnetIds")
                .value(String.join(",", network.publicSubnetIds()))
                .description("Comma-separated public subnet IDs for aws ecs run-task")
                .build();
        CfnOutput.Builder.create(this, "PrefectDatabaseInitTaskDefinitionArn")
                .value(prefect.databaseInitTaskDefinition().getTaskDefinitionArn())
                .description("Run this task to create the prefect database before enabling services")
                .build();
        CfnOutput.Builder.create(this, "PrefectDatabaseInitSecurityGroupId")
                .value(prefect.serverSecurityGroup().getSecurityGroupId())
                .description("Security group to use for the Prefect database initialization task")
                .build();
        CfnOutput.Builder.create(this, "GeoLyseMigrationTaskDefinitionArn")
                .value(backend.migrationTaskDefinition().getTaskDefinitionArn())
                .description("Run this task to apply Alembic migrations to the geolyse database")
                .build();
        CfnOutput.Builder.create(this, "GeoLyseMigrationSecurityGroupId")
                .value(backend.securityGroup().getSecurityGroupId())
                .description("Security group to use for the GEOlyse Alembic migration task")
                .build();
    }

}
