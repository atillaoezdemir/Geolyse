package dev.geolyse.infra.constructs;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

import dev.geolyse.infra.config.GeoLyseConfig;
import software.amazon.awscdk.Duration;
import software.amazon.awscdk.services.ec2.Port;
import software.amazon.awscdk.services.ec2.SecurityGroup;
import software.amazon.awscdk.services.ec2.SubnetSelection;
import software.amazon.awscdk.services.ec2.Vpc;
import software.amazon.awscdk.services.ecr.assets.DockerImageAsset;
import software.amazon.awscdk.services.ecs.CloudMapOptions;
import software.amazon.awscdk.services.ecs.Cluster;
import software.amazon.awscdk.services.ecs.ContainerImage;
import software.amazon.awscdk.services.ecs.DeploymentCircuitBreaker;
import software.amazon.awscdk.services.ecs.FargateService;
import software.amazon.awscdk.services.ecs.FargateTaskDefinition;
import software.amazon.awscdk.services.ecs.HealthCheck;
import software.amazon.awscdk.services.ecs.Protocol;
import software.amazon.awscdk.services.ecs.Secret;
import software.amazon.awscdk.services.secretsmanager.ISecret;
import software.constructs.Construct;

public final class PrefectConstruct extends Construct {
    private final String apiUrl;
    private final SecurityGroup serverSecurityGroup;
    private final SecurityGroup workerSecurityGroup;
    private final FargateService serverService;
    private final FargateService workerService;
    private FargateTaskDefinition workerTaskDefinition;
    private final FargateTaskDefinition databaseInitTaskDefinition;

    public PrefectConstruct(Construct scope, String id, PrefectConstructProps props) {
        super(scope, id);

        this.apiUrl = "http://prefect." + GeoLyseCdk.SERVICE_NAMESPACE + ":"
                + GeoLyseCdk.PREFECT_PORT + "/api";
        this.serverSecurityGroup = SecurityGroup.Builder.create(this, "PrefectServerSecurityGroup")
                .vpc(props.vpc())
                .allowAllOutbound(true)
                .build();
        GeoLyseCdk.preserveLogicalId(serverSecurityGroup, "PrefectServerSecurityGroup1CC91727");

        this.workerSecurityGroup = SecurityGroup.Builder.create(this, "PrefectWorkerSecurityGroup")
                .vpc(props.vpc())
                .allowAllOutbound(true)
                .build();
        GeoLyseCdk.preserveLogicalId(workerSecurityGroup, "PrefectWorkerSecurityGroup07F9187C");

        this.serverService = createServerService(props);
        this.workerService = createWorkerService(props);
        this.workerService.getNode().addDependency(serverService);
        this.databaseInitTaskDefinition = createDatabaseInitTaskDefinition(props);
    }

    public String apiUrl() { return apiUrl; }
    public SecurityGroup serverSecurityGroup() { return serverSecurityGroup; }
    public SecurityGroup workerSecurityGroup() { return workerSecurityGroup; }
    public FargateService serverService() { return serverService; }
    public FargateService workerService() { return workerService; }
    public FargateTaskDefinition databaseInitTaskDefinition() { return databaseInitTaskDefinition; }
    public FargateTaskDefinition workerTaskDefinition() { return workerTaskDefinition; }

    public void allowApiFrom(SecurityGroup source, String description) {
        serverSecurityGroup.addIngressRule(source, Port.tcp(GeoLyseCdk.PREFECT_PORT), description);
    }

    private FargateService createServerService(PrefectConstructProps props) {
        FargateTaskDefinition taskDefinition = FargateTaskDefinition.Builder.create(this, "PrefectServerTask")
                .cpu(props.config().prefectServerCpu())
                .memoryLimitMiB(props.config().prefectServerMemoryMiB())
                .build();
        DatabaseConnection prefectDatabase = props.prefectDatabase();

        var container = taskDefinition.addContainer("PrefectServerContainer",
                software.amazon.awscdk.services.ecs.ContainerDefinitionOptions.builder()
                        .image(ContainerImage.fromRegistry("prefecthq/prefect:2.16.6-python3.12"))
                        .logging(ServiceSupport.logDriver(
                                this, "prefect-server", "PrefectServerLogGroupC051DC2B"))
                        .environment(databaseEnvironment(prefectDatabase, props.config()))
                        .secrets(Map.of(
                                "DB_PASSWORD",
                                Secret.fromSecretsManager(prefectDatabase.credentialsSecret(), "password")))
                        .command(List.of(
                                "/bin/bash",
                                "-lc",
                                "export PREFECT_API_DATABASE_CONNECTION_URL=\"postgresql+asyncpg://"
                                        + "$DB_USERNAME:$DB_PASSWORD@$DB_HOST:$DB_PORT/$DB_NAME"
                                        + "?ssl=$DB_SSLMODE\" && "
                                        + "prefect server database upgrade -y && "
                                        + "prefect server start --host 0.0.0.0"))
                        .healthCheck(HealthCheck.builder()
                                .command(List.of(
                                        "CMD-SHELL",
                                        "python - <<'PY'\n"
                                                + "import urllib.request\n"
                                                + "urllib.request.urlopen('http://localhost:4200/api/health', timeout=2)\n"
                                                + "PY"))
                                .interval(Duration.seconds(30))
                                .timeout(Duration.seconds(5))
                                .retries(3)
                                .startPeriod(Duration.seconds(90))
                                .build())
                        .build());
        container.addPortMappings(software.amazon.awscdk.services.ecs.PortMapping.builder()
                .containerPort(GeoLyseCdk.PREFECT_PORT)
                .protocol(Protocol.TCP)
                .build());
        prefectDatabase.credentialsSecret().grantRead(taskDefinition.getExecutionRole());
        preserveServerTaskLogicalIds(taskDefinition);

        FargateService service = FargateService.Builder.create(this, "PrefectServerService")
                .cluster(props.cluster())
                .taskDefinition(taskDefinition)
                .desiredCount(props.config().prefectServerDesiredCount())
                .assignPublicIp(true)
                .circuitBreaker(DeploymentCircuitBreaker.builder().rollback(true).build())
                .minHealthyPercent(100)
                .vpcSubnets(props.publicSubnets())
                .securityGroups(List.of(serverSecurityGroup))
                .cloudMapOptions(CloudMapOptions.builder()
                        .name("prefect")
                        .containerPort(GeoLyseCdk.PREFECT_PORT)
                        .build())
                .build();
        GeoLyseCdk.preserveLogicalId(service, "PrefectServerService14021916");
        GeoLyseCdk.preserveChildLogicalId(
                service, "CloudmapService", "PrefectServerServiceCloudmapService0DCA54DC");
        return service;
    }

    private FargateService createWorkerService(PrefectConstructProps props) {
        FargateTaskDefinition taskDefinition = FargateTaskDefinition.Builder.create(this, "PrefectWorkerTask")
                .cpu(props.config().prefectWorkerCpu())
                .memoryLimitMiB(props.config().prefectWorkerMemoryMiB())
                .build();
        this.workerTaskDefinition = taskDefinition;
        DatabaseConnection applicationDatabase = props.applicationDatabase();

        var container = taskDefinition.addContainer("PrefectWorkerContainer",
                software.amazon.awscdk.services.ecs.ContainerDefinitionOptions.builder()
                        .image(ContainerImage.fromDockerImageAsset(props.applicationImage()))
                        .logging(ServiceSupport.logDriver(
                                this, "prefect-worker", "PrefectWorkerLogGroupEF2B57EC"))
                        .environment(workerEnvironment(applicationDatabase, props.config()))
                        .secrets(workerSecrets(applicationDatabase, props.geminiApiKeySecret()))
                        .command(List.of(
                                "/bin/bash",
                                "-lc",
                                "export DATABASE_URL=\"postgresql+psycopg://$DB_USERNAME:$DB_PASSWORD"
                                        + "@$DB_HOST:$DB_PORT/$DB_NAME?sslmode=$DB_SSLMODE\"\n"
                                        + "python - <<'PY'\n"
                                        + "import time, urllib.request\n"
                                        + "while True:\n"
                                        + "    try:\n"
                                        + "        urllib.request.urlopen('"
                                        + apiUrl
                                        + "/health', timeout=2)\n"
                                        + "        break\n"
                                        + "    except Exception:\n"
                                        + "        time.sleep(2)\n"
                                        + "PY\n"
                                        + "prefect work-pool create default-pool --type process || true\n"
                                        + "prefect deploy --all\n"
                                        + "prefect worker start --pool default-pool"))
                        .build());
        applicationDatabase.credentialsSecret().grantRead(taskDefinition.getExecutionRole());
        if (props.geminiApiKeySecret() != null) {
            props.geminiApiKeySecret().grantRead(taskDefinition.getExecutionRole());
        }
        preserveWorkerTaskLogicalIds(taskDefinition);

        FargateService service = FargateService.Builder.create(this, "PrefectWorkerService")
                .cluster(props.cluster())
                .taskDefinition(taskDefinition)
                .desiredCount(props.config().prefectWorkerDesiredCount())
                .assignPublicIp(true)
                .circuitBreaker(DeploymentCircuitBreaker.builder().rollback(true).build())
                .minHealthyPercent(100)
                .vpcSubnets(props.publicSubnets())
                .securityGroups(List.of(workerSecurityGroup))
                .build();
        GeoLyseCdk.preserveLogicalId(service, "PrefectWorkerServiceC8D7BD95");
        return service;
    }

    private FargateTaskDefinition createDatabaseInitTaskDefinition(PrefectConstructProps props) {
        FargateTaskDefinition taskDefinition = FargateTaskDefinition.Builder.create(
                        this, "PrefectDatabaseInitTask")
                .cpu(props.config().apiCpu())
                .memoryLimitMiB(props.config().apiMemoryMiB())
                .build();
        DatabaseConnection managedApplicationDatabase = props.managedApplicationDatabase();

        taskDefinition.addContainer("PrefectDatabaseInitContainer",
                software.amazon.awscdk.services.ecs.ContainerDefinitionOptions.builder()
                        .image(ContainerImage.fromDockerImageAsset(props.applicationImage()))
                        .logging(ServiceSupport.logDriver(
                                this, "prefect-db-init", "PrefectDatabaseInitLogGroup"))
                        .environment(Map.of(
                                "DB_HOST", managedApplicationDatabase.host(),
                                "DB_PORT", Integer.toString(managedApplicationDatabase.port()),
                                "DB_USERNAME", managedApplicationDatabase.username(),
                                "APP_DB_NAME", managedApplicationDatabase.databaseName(),
                                "PREFECT_DB_NAME", GeoLyseCdk.PREFECT_DB_NAME,
                                "ENVIRONMENT", props.config().environmentName()))
                        .secrets(Map.of(
                                "DB_PASSWORD",
                                Secret.fromSecretsManager(
                                        managedApplicationDatabase.credentialsSecret(), "password")))
                        .command(List.of("python", "/app/infra/scripts/init_prefect_database.py"))
                        .build());
        managedApplicationDatabase.credentialsSecret().grantRead(taskDefinition.getExecutionRole());
        return taskDefinition;
    }

    private Map<String, String> databaseEnvironment(DatabaseConnection database, GeoLyseConfig config) {
        return Map.of(
                "DB_HOST", database.host(),
                "DB_PORT", Integer.toString(database.port()),
                "DB_NAME", database.databaseName(),
                "DB_USERNAME", database.username(),
                "DB_SSLMODE", database.sslMode(),
                "PREFECT_UI_API_URL", apiUrl,
                "ENVIRONMENT", config.environmentName());
    }

    private Map<String, String> workerEnvironment(DatabaseConnection database, GeoLyseConfig config) {
        var environment = new HashMap<>(databaseEnvironment(database, config));
        environment.put("PREFECT_API_URL", apiUrl);
        environment.put("PREFECT_RESULTS_PERSIST_BY_DEFAULT", "true");
        environment.put("PYTHONPATH", "/app/services/pipeline/src:/app");
        environment.put("GEMINI_MODEL", config.geminiModel());
        environment.put("PIPELINE_EMAIL_NOTIFICATIONS_ENABLED", Boolean.toString(config.emailNotificationsEnabled()));
        if (config.emailNotificationsEnabled()) {
            environment.put("PIPELINE_EMAIL_PROVIDER", config.emailProvider());
            environment.put("PIPELINE_EMAIL_SENDER", config.emailSender());
            environment.put("PIPELINE_EMAIL_REGION", config.emailRegion());
        }
        environment.put("GEMINI_TIMEOUT_SECONDS", "30");
        environment.put("GEMINI_RETRY_COUNT", "3");
        environment.put("GEMINI_MIN_REQUEST_INTERVAL_SECONDS", "6");
        environment.put("PAGE_AGGREGATION_BATCH_SIZE", "5");
        environment.put("HTML_LLM_PAGE_BATCH_SIZE", "5");
        environment.put("GEMINI_INPUT_USD_PER_MILLION_TOKENS", config.geminiInputUsdPerMillionTokens());
        environment.put("GEMINI_OUTPUT_USD_PER_MILLION_TOKENS", config.geminiOutputUsdPerMillionTokens());
        return environment;
    }

    private Map<String, Secret> workerSecrets(DatabaseConnection database, ISecret geminiApiKeySecret) {
        var secrets = new HashMap<String, Secret>();
        secrets.put("DB_PASSWORD", Secret.fromSecretsManager(database.credentialsSecret(), "password"));
        if (geminiApiKeySecret != null) {
            secrets.put("GEMINI_API_KEY", Secret.fromSecretsManager(geminiApiKeySecret));
        }
        return secrets;
    }

    private void preserveServerTaskLogicalIds(FargateTaskDefinition taskDefinition) {
        GeoLyseCdk.preserveLogicalId(taskDefinition, "PrefectServerTask023E3C8E");
        GeoLyseCdk.preserveChildLogicalId(taskDefinition, "TaskRole", "PrefectServerTaskTaskRoleCCC7A179");
        Construct executionRole = (Construct) taskDefinition.getNode().findChild("ExecutionRole");
        GeoLyseCdk.preserveLogicalId(executionRole, "PrefectServerTaskExecutionRoleDF0995EC");
        GeoLyseCdk.preserveChildLogicalId(
                executionRole, "DefaultPolicy", "PrefectServerTaskExecutionRoleDefaultPolicyD1A7584F");
    }

    private void preserveWorkerTaskLogicalIds(FargateTaskDefinition taskDefinition) {
        GeoLyseCdk.preserveLogicalId(taskDefinition, "PrefectWorkerTaskF68D35A1");
        GeoLyseCdk.preserveChildLogicalId(taskDefinition, "TaskRole", "PrefectWorkerTaskTaskRoleCA39933A");
        Construct executionRole = (Construct) taskDefinition.getNode().findChild("ExecutionRole");
        GeoLyseCdk.preserveLogicalId(executionRole, "PrefectWorkerTaskExecutionRoleF4F87ECB");
        GeoLyseCdk.preserveChildLogicalId(
                executionRole, "DefaultPolicy", "PrefectWorkerTaskExecutionRoleDefaultPolicy6709E4F7");
    }

    public record PrefectConstructProps(
            Cluster cluster,
            Vpc vpc,
            SubnetSelection publicSubnets,
            DockerImageAsset applicationImage,
            DatabaseConnection managedApplicationDatabase,
            DatabaseConnection prefectDatabase,
            DatabaseConnection applicationDatabase,
            ISecret geminiApiKeySecret,
            GeoLyseConfig config) {
    }
}
