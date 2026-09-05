package dev.geolyse.infra.constructs;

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
import software.amazon.awscdk.services.ecs.Protocol;
import software.constructs.Construct;

public final class FrontendConstruct extends Construct {
    private final SecurityGroup securityGroup;
    private final FargateService service;

    public FrontendConstruct(Construct scope, String id, FrontendConstructProps props) {
        super(scope, id);

        this.securityGroup = SecurityGroup.Builder.create(this, "FrontendSecurityGroup")
                .vpc(props.vpc())
                .allowAllOutbound(true)
                .build();
        GeoLyseCdk.preserveLogicalId(securityGroup, "FrontendSecurityGroup69AD9D5B");

        FargateTaskDefinition taskDefinition = FargateTaskDefinition.Builder.create(this, "FrontendTask")
                .cpu(props.config().frontendCpu())
                .memoryLimitMiB(props.config().frontendMemoryMiB())
                .build();

        var container = taskDefinition.addContainer("FrontendContainer",
                software.amazon.awscdk.services.ecs.ContainerDefinitionOptions.builder()
                        .image(ContainerImage.fromDockerImageAsset(props.frontendImage()))
                        .logging(ServiceSupport.logDriver(this, "frontend", "FrontendLogGroupCE4F14E0"))
                        .environment(Map.of(
                                "NEXT_PUBLIC_API_URL", props.config().frontendPublicApiUrl(),
                                "NODE_ENV", "production",
                                "ENVIRONMENT", props.config().environmentName()))
                        .command(List.of("npm", "run", "start", "--", "--hostname", "0.0.0.0",
                                "--port", "3000"))
                        .build());
        container.addPortMappings(software.amazon.awscdk.services.ecs.PortMapping.builder()
                .containerPort(GeoLyseCdk.FRONTEND_PORT)
                .protocol(Protocol.TCP)
                .build());
        preserveFrontendTaskLogicalIds(taskDefinition);

        this.service = FargateService.Builder.create(this, "FrontendService")
                .cluster(props.cluster())
                .taskDefinition(taskDefinition)
                .desiredCount(props.config().frontendDesiredCount())
                .assignPublicIp(true)
                .circuitBreaker(DeploymentCircuitBreaker.builder().rollback(true).build())
                .minHealthyPercent(100)
                .vpcSubnets(props.publicSubnets())
                .securityGroups(List.of(securityGroup))
                .build();
        GeoLyseCdk.preserveLogicalId(service, "FrontendServiceBC94BA93");
        if (props.config().enableServiceAutoscaling()) {
            addFrontendScaling(service);
        }
    }

    public SecurityGroup securityGroup() {
        return securityGroup;
    }

    public FargateService service() {
        return service;
    }

    public void allowHttpFrom(SecurityGroup source) {
        securityGroup.addIngressRule(source, Port.tcp(GeoLyseCdk.FRONTEND_PORT),
                "Frontend traffic from public ALB");
    }

    private void preserveFrontendTaskLogicalIds(FargateTaskDefinition taskDefinition) {
        GeoLyseCdk.preserveLogicalId(taskDefinition, "FrontendTask1FBAEF7E");
        GeoLyseCdk.preserveChildLogicalId(taskDefinition, "TaskRole", "FrontendTaskTaskRole1362EC30");
        Construct executionRole = (Construct) taskDefinition.getNode().findChild("ExecutionRole");
        GeoLyseCdk.preserveLogicalId(executionRole, "FrontendTaskExecutionRole408DF79F");
        GeoLyseCdk.preserveChildLogicalId(
                executionRole, "DefaultPolicy", "FrontendTaskExecutionRoleDefaultPolicyC7FD0E65");
    }

    private void addFrontendScaling(FargateService frontendService) {
        var scaling = frontendService.autoScaleTaskCount(EnableScalingProps.builder()
                .minCapacity(1)
                .maxCapacity(2)
                .build());
        scaling.scaleOnCpuUtilization("FrontendScalingCpu",
                software.amazon.awscdk.services.ecs.CpuUtilizationScalingProps.builder()
                        .targetUtilizationPercent(65)
                        .scaleInCooldown(Duration.seconds(120))
                        .scaleOutCooldown(Duration.seconds(60))
                        .build());

        Construct taskCount = (Construct) frontendService.getNode().findChild("TaskCount");
        Construct target = (Construct) taskCount.getNode().findChild("Target");
        GeoLyseCdk.preserveLogicalId(target, "FrontendServiceTaskCountTarget125583E9");
        GeoLyseCdk.preserveChildLogicalId(
                target, "FrontendScalingCpu", "FrontendServiceTaskCountTargetFrontendScalingCpu122ADE7B");
    }

    public record FrontendConstructProps(
            Cluster cluster,
            Vpc vpc,
            SubnetSelection publicSubnets,
            DockerImageAsset frontendImage,
            GeoLyseConfig config) {
    }
}
