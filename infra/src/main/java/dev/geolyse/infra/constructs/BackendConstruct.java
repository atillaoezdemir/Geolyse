package dev.geolyse.infra.constructs;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

import dev.geolyse.infra.config.GeoLyseConfig;
import software.amazon.awscdk.Duration;
import software.amazon.awscdk.services.applicationautoscaling.EnableScalingProps;
import software.amazon.awscdk.services.ec2.Port;
import software.amazon.awscdk.services.ec2.SecurityGroup;
import software.amazon.awscdk.services.ec2.SubnetSelection;
import software.amazon.awscdk.services.ec2.Vpc;
import software.amazon.awscdk.services.ecr.assets.DockerImageAsset;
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

public final class BackendConstruct extends Construct {

    private final SecurityGroup securityGroup;
    private final FargateService service;
    private final FargateTaskDefinition migrationTaskDefinition;

    public BackendConstruct(
            Construct scope,
            String id,
            BackendConstructProps props) {

        super(scope, id);

        this.securityGroup = SecurityGroup.Builder.create(this, "ApiSecurityGroup")
                .vpc(props.vpc())
                .allowAllOutbound(true)
                .build();

        GeoLyseCdk.preserveLogicalId(
                securityGroup,
                "ApiSecurityGroup4E5BB726");

        /*
         * API TASK
         */
        FargateTaskDefinition taskDefinition =
                FargateTaskDefinition.Builder.create(this, "ApiTask")
                        .cpu(props.config().apiCpu())
                        .memoryLimitMiB(props.config().apiMemoryMiB())
                        .build();

        var container = taskDefinition.addContainer(
                "ApiContainer",
                software.amazon.awscdk.services.ecs.ContainerDefinitionOptions.builder()
                        .image(
                                ContainerImage.fromDockerImageAsset(
                                        props.applicationImage()))
                        .logging(
                                ServiceSupport.logDriver(
                                        this,
                                        "api",
                                        "ApiLogGroup1DEDFC07"))
                        .environment(apiEnvironment(props))
                        .secrets(apiSecrets(props))
                        .command(List.of(
                                "sh",
                                "-c",
                                "export DATABASE_URL=\"postgresql+psycopg://"
                                        + "$DB_USERNAME:$DB_PASSWORD"
                                        + "@$DB_HOST:$DB_PORT/$DB_NAME"
                                        + "?sslmode=$DB_SSLMODE\" && "
                                        + "uvicorn services.api.src.main:app "
                                        + "--host 0.0.0.0 "
                                        + "--port 8000"))
                        .healthCheck(
                                HealthCheck.builder()
                                        .command(List.of(
                                                "CMD-SHELL",
                                                "curl -f "
                                                        + "http://localhost:8000/health/live "
                                                        + "|| exit 1"))
                                        .interval(Duration.seconds(30))
                                        .timeout(Duration.seconds(5))
                                        .retries(3)
                                        .startPeriod(Duration.seconds(60))
                                        .build())
                        .build());

        container.addPortMappings(
                software.amazon.awscdk.services.ecs.PortMapping.builder()
                        .containerPort(GeoLyseCdk.API_PORT)
                        .protocol(Protocol.TCP)
                        .build());

        /*
         * IMPORTANT:
         *
         * ECS retrieves secrets before the application container starts.
         * Therefore Secrets Manager access must be granted to the
         * TASK EXECUTION ROLE, not only to the application task role.
         */
        grantApiSecretAccess(taskDefinition, props);

        preserveApiTaskLogicalIds(taskDefinition);

        /*
         * API SERVICE
         */
        this.service =
                FargateService.Builder.create(this, "ApiService")
                        .cluster(props.cluster())
                        .taskDefinition(taskDefinition)
                        .desiredCount(props.config().apiDesiredCount())
                        .assignPublicIp(true)
                        .circuitBreaker(
                                DeploymentCircuitBreaker.builder()
                                        .rollback(true)
                                        .build())
                        .minHealthyPercent(100)
                        .vpcSubnets(props.publicSubnets())
                        .securityGroups(List.of(securityGroup))
                        .build();

        GeoLyseCdk.preserveLogicalId(
                service,
                "ApiServiceC9037CF0");

        if (props.config().enableServiceAutoscaling()) {
            addApiScaling(service);
        }

        /*
         * ONE-OFF ALEMBIC MIGRATION TASK
         */
        this.migrationTaskDefinition =
                createMigrationTaskDefinition(props);
    }

    public SecurityGroup securityGroup() {
        return securityGroup;
    }

    public FargateService service() {
        return service;
    }

    public FargateTaskDefinition migrationTaskDefinition() {
        return migrationTaskDefinition;
    }

    public void allowHttpFrom(SecurityGroup source) {
        securityGroup.addIngressRule(
                source,
                Port.tcp(GeoLyseCdk.API_PORT),
                "API traffic from public ALB");
    }

    /*
     * GEOlyse application database migration.
     *
     * In managed DB mode this points to the CDK RDS application DB.
     * In external DB mode this points to the existing external RDS.
     */
    private FargateTaskDefinition createMigrationTaskDefinition(
            BackendConstructProps props) {

        FargateTaskDefinition taskDefinition =
                FargateTaskDefinition.Builder.create(
                                this,
                                "GeoLyseMigrationTask")
                        .cpu(props.config().apiCpu())
                        .memoryLimitMiB(props.config().apiMemoryMiB())
                        .build();

        taskDefinition.addContainer(
                "MigrationContainer",
                software.amazon.awscdk.services.ecs.ContainerDefinitionOptions.builder()
                        .image(
                                ContainerImage.fromDockerImageAsset(
                                        props.applicationImage()))
                        .logging(
                                ServiceSupport.logDriver(
                                        this,
                                        "geolyse-migration",
                                        "GeoLyseMigrationLogGroup"))
                        .environment(Map.of(
                                "DB_HOST",
                                props.applicationDatabase().host(),

                                "DB_NAME",
                                props.applicationDatabase().databaseName(),

                                "DB_USERNAME",
                                props.applicationDatabase().username(),

                                "DB_PORT",
                                Integer.toString(props.applicationDatabase().port()),

                                "DB_SSLMODE",
                                props.applicationDatabase().sslMode(),

                                "PYTHONPATH",
                                "/app/services/pipeline/src:/app",

                                "ENVIRONMENT",
                                props.config().environmentName()))
                        .secrets(Map.of(
                                "DB_PASSWORD",
                                Secret.fromSecretsManager(
                                        props.applicationDatabase().credentialsSecret(),
                                        "password")))
                        .command(List.of(
                                "sh",
                                "-c",
                                "export DATABASE_URL=\"postgresql+psycopg://"
                                        + "$DB_USERNAME:$DB_PASSWORD"
                                        + "@$DB_HOST:5432/$DB_NAME"
                                        + "?sslmode=require\" && "
                                        + "alembic upgrade head"))
                        .build());

        /*
         * Required because ECS injects DB_PASSWORD before starting
         * MigrationContainer.
         */
        props.applicationDatabase().credentialsSecret()
                .grantRead(taskDefinition.getExecutionRole());

        return taskDefinition;
    }

    /*
     * Static/non-secret API environment variables.
     */
    private Map<String, String> apiEnvironment(
            BackendConstructProps props) {

        return Map.ofEntries(
                Map.entry(
                        "PREFECT_API_URL",
                        props.prefectApiUrl()),

                Map.entry(
                        "DB_HOST",
                        props.applicationDatabase().host()),

                Map.entry(
                        "DB_NAME",
                        props.applicationDatabase().databaseName()),

                Map.entry(
                        "DB_USERNAME",
                        props.applicationDatabase().username()),

                Map.entry(
                        "DB_PORT",
                        Integer.toString(props.applicationDatabase().port())),

                Map.entry(
                        "DB_SSLMODE",
                        props.applicationDatabase().sslMode()),

                Map.entry(
                        "PYTHONPATH",
                        "/app/services/pipeline/src:/app"),

                Map.entry(
                        "GEMINI_MODEL",
                        props.config().geminiModel()),

                Map.entry(
                        "GEMINI_INPUT_USD_PER_MILLION_TOKENS",
                        props.config().geminiInputUsdPerMillionTokens()),

                Map.entry(
                        "GEMINI_OUTPUT_USD_PER_MILLION_TOKENS",
                        props.config().geminiOutputUsdPerMillionTokens()),

                Map.entry(
                        "COPILOT_ENABLED",
                        Boolean.toString(props.config().copilotEnabled())),

                Map.entry(
                        "COPILOT_RETENTION_DAYS",
                        Integer.toString(props.config().copilotRetentionDays())),

                Map.entry(
                        "COPILOT_MAX_MESSAGE_CHARS",
                        Integer.toString(props.config().copilotMaxMessageChars())),

                Map.entry(
                        "COPILOT_MAX_CONTEXT_TOKENS",
                        Integer.toString(props.config().copilotMaxContextTokens())),

                Map.entry(
                        "COPILOT_MAX_OUTPUT_TOKENS",
                        Integer.toString(props.config().copilotMaxOutputTokens())),

                Map.entry(
                        "COPILOT_ACTION_TTL_SECONDS",
                        Integer.toString(props.config().copilotActionTtlSeconds())),

                Map.entry(
                        "COPILOT_MAX_CONCURRENT_REQUESTS",
                        Integer.toString(props.config().copilotMaxConcurrentRequests())),

                Map.entry(
                        "AUTH_REFRESH_COOKIE_SECURE",
                        "true"),

                Map.entry(
                        "API_DOCS_ENABLED",
                        "false"),

                Map.entry(
                        "CORS_ALLOWED_ORIGINS",
                        props.config().corsAllowedOrigins()),

                Map.entry(
                        "PROJECT_ANALYSIS_DEPLOYMENT_NAME",
                        "project-analysis-flow/project-analysis"),

                Map.entry(
                        "ENVIRONMENT",
                        props.config().environmentName()));
    }

    /*
     * Secrets injected into ApiContainer.
     */
    private Map<String, Secret> apiSecrets(
            BackendConstructProps props) {

        var secrets = new HashMap<String, Secret>();

        secrets.put(
                "DB_PASSWORD",
                Secret.fromSecretsManager(
                        props.applicationDatabase().credentialsSecret(),
                        "password"));

        secrets.put(
                "AUTH_JWT_SECRET",
                Secret.fromSecretsManager(
                        props.authJwtSecret()));

        if (props.geminiApiKeySecret() != null) {
            secrets.put(
                    "GEMINI_API_KEY",
                    Secret.fromSecretsManager(
                            props.geminiApiKeySecret()));
        }

        return secrets;
    }

    /*
     * Grant ECS execution role access to every secret injected into
     * ApiContainer.
     */
    private void grantApiSecretAccess(
            FargateTaskDefinition taskDefinition,
            BackendConstructProps props) {

        props.applicationDatabase().credentialsSecret()
                .grantRead(taskDefinition.getExecutionRole());

        props.authJwtSecret()
                .grantRead(taskDefinition.getExecutionRole());

        if (props.geminiApiKeySecret() != null) {
            props.geminiApiKeySecret()
                    .grantRead(taskDefinition.getExecutionRole());
        }
    }

    private void preserveApiTaskLogicalIds(
            FargateTaskDefinition taskDefinition) {

        GeoLyseCdk.preserveLogicalId(
                taskDefinition,
                "ApiTask011D0955");

        GeoLyseCdk.preserveChildLogicalId(
                taskDefinition,
                "TaskRole",
                "ApiTaskTaskRoleD15A20E9");

        Construct executionRole =
                (Construct) taskDefinition
                        .getNode()
                        .findChild("ExecutionRole");

        GeoLyseCdk.preserveLogicalId(
                executionRole,
                "ApiTaskExecutionRoleC2344606");

        GeoLyseCdk.preserveChildLogicalId(
                executionRole,
                "DefaultPolicy",
                "ApiTaskExecutionRoleDefaultPolicyB5439AFC");
    }

    private void addApiScaling(
            FargateService apiService) {

        var scaling =
                apiService.autoScaleTaskCount(
                        EnableScalingProps.builder()
                                .minCapacity(1)
                                .maxCapacity(2)
                                .build());

        scaling.scaleOnCpuUtilization(
                "ApiScalingCpu",
                software.amazon.awscdk.services.ecs.CpuUtilizationScalingProps.builder()
                        .targetUtilizationPercent(65)
                        .scaleInCooldown(Duration.seconds(120))
                        .scaleOutCooldown(Duration.seconds(60))
                        .build());

        Construct taskCount =
                (Construct) apiService
                        .getNode()
                        .findChild("TaskCount");

        Construct target =
                (Construct) taskCount
                        .getNode()
                        .findChild("Target");

        GeoLyseCdk.preserveLogicalId(
                target,
                "ApiServiceTaskCountTargetBFC64025");

        GeoLyseCdk.preserveChildLogicalId(
                target,
                "ApiScalingCpu",
                "ApiServiceTaskCountTargetApiScalingCpu3FA20CBA");
    }

    public record BackendConstructProps(
            Cluster cluster,
            Vpc vpc,
            SubnetSelection publicSubnets,
            DockerImageAsset applicationImage,

            DatabaseConnection applicationDatabase,

            ISecret authJwtSecret,
            ISecret geminiApiKeySecret,

            String prefectApiUrl,
            GeoLyseConfig config) {
    }
}
