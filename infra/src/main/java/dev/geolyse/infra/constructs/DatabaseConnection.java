package dev.geolyse.infra.constructs;

import software.amazon.awscdk.services.secretsmanager.ISecret;

/** A database endpoint and its credential secret for one ECS workload. */
public record DatabaseConnection(
        String host,
        int port,
        String databaseName,
        String username,
        String sslMode,
        ISecret credentialsSecret) {
}
