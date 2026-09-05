package dev.geolyse.infra.constructs;

import software.amazon.awscdk.RemovalPolicy;
import software.amazon.awscdk.services.ecs.AwsLogDriverProps;
import software.amazon.awscdk.services.ecs.LogDriver;
import software.amazon.awscdk.services.logs.LogGroup;
import software.amazon.awscdk.services.logs.RetentionDays;
import software.constructs.Construct;

final class ServiceSupport {
    private ServiceSupport() {
    }

    static LogDriver logDriver(Construct scope, String serviceName, String legacyLogicalId) {
        LogGroup logGroup = LogGroup.Builder.create(scope, GeoLyseCdk.titleCase(serviceName) + "LogGroup")
                .logGroupName("/ecs/geolyse/" + serviceName)
                .retention(RetentionDays.ONE_MONTH)
                .removalPolicy(RemovalPolicy.DESTROY)
                .build();
        GeoLyseCdk.preserveLogicalId(logGroup, legacyLogicalId);
        return LogDriver.awsLogs(AwsLogDriverProps.builder()
                .logGroup(logGroup)
                .streamPrefix(serviceName)
                .build());
    }
}
