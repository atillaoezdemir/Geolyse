package dev.geolyse.infra.config;

import java.io.IOException;
import java.io.Reader;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Properties;

import software.amazon.awscdk.RemovalPolicy;

public final class GeoLyseConfig {
    private static final Path CONFIG_PATH = Path.of("application.properties");

    private final boolean servicesEnabled;
    private final String environmentName;
    private final String awsAccount;
    private final String awsRegion;

    private final int apiDesiredCount;
    private final int frontendDesiredCount;
    private final int prefectServerDesiredCount;
    private final int prefectWorkerDesiredCount;

    private final int apiCpu;
    private final int apiMemoryMiB;
    private final int frontendCpu;
    private final int frontendMemoryMiB;
    private final int prefectServerCpu;
    private final int prefectServerMemoryMiB;
    private final int prefectWorkerCpu;
    private final int prefectWorkerMemoryMiB;

    private final String geminiModel;
    private final String geminiInputUsdPerMillionTokens;
    private final String geminiOutputUsdPerMillionTokens;
    private final String corsAllowedOrigins;
    private final String frontendPublicApiUrl;

    private final boolean copilotEnabled;
    private final int copilotRetentionDays;
    private final int copilotMaxMessageChars;
    private final int copilotMaxContextTokens;
    private final int copilotMaxOutputTokens;
    private final int copilotActionTtlSeconds;
    private final int copilotMaxConcurrentRequests;

    private final boolean httpsEnabled;
    private final String httpsDomainName;
    private final String httpsCertificateArn;

    private final boolean emailNotificationsEnabled;
    private final String emailProvider;
    private final String emailSender;
    private final String emailRegion;
    private final String emailIdentityType;
    private final String emailDomain;

    private final RemovalPolicy rdsRemovalPolicy;
    private final int databaseBackupRetentionDays;

    private final String authJwtSecretArn;

    private final boolean geminiEnabled;
    private final String geminiApiKeySecretArn;

    private final DatabaseMode databaseMode;
    private final String externalDatabaseHost;
    private final int externalDatabasePort;
    private final String externalDatabaseName;
    private final String externalDatabaseUsername;
    private final String externalDatabaseSecretArn;
    private final String externalDatabaseSslMode;
    private final String managedDatabaseSslMode;

    private GeoLyseConfig(Properties properties) {
        this.servicesEnabled =
                booleanValue(properties, "services.enabled", false);

        this.environmentName =
                stringValue(properties, "environment", "dev");

        this.awsAccount =
                requiredString(properties, "aws.account");

        this.awsRegion =
                requiredString(properties, "aws.region");

        this.apiDesiredCount =
                positiveInt(properties, "api.desiredCount", 1);

        this.frontendDesiredCount =
                positiveInt(properties, "frontend.desiredCount", 1);

        this.prefectServerDesiredCount =
                positiveInt(properties, "prefectServer.desiredCount", 1);

        this.prefectWorkerDesiredCount =
                positiveInt(properties, "prefectWorker.desiredCount", 1);

        this.apiCpu =
                positiveInt(properties, "api.cpu", 512);

        this.apiMemoryMiB =
                positiveInt(properties, "api.memoryMiB", 1024);

        this.frontendCpu =
                positiveInt(properties, "frontend.cpu", 256);

        this.frontendMemoryMiB =
                positiveInt(properties, "frontend.memoryMiB", 512);

        this.prefectServerCpu =
                positiveInt(properties, "prefectServer.cpu", 512);

        this.prefectServerMemoryMiB =
                positiveInt(properties, "prefectServer.memoryMiB", 1024);

        this.prefectWorkerCpu =
                positiveInt(properties, "prefectWorker.cpu", 1024);

        this.prefectWorkerMemoryMiB =
                positiveInt(properties, "prefectWorker.memoryMiB", 2048);

        this.geminiModel =
                stringValue(properties, "gemini.model", "gemini-3.1-flash-lite");

        this.geminiInputUsdPerMillionTokens =
                stringValue(properties, "gemini.inputUsdPerMillionTokens", "0.25");

        this.geminiOutputUsdPerMillionTokens =
                stringValue(properties, "gemini.outputUsdPerMillionTokens", "1.50");

        this.corsAllowedOrigins =
                stringValue(properties, "cors.allowedOrigins", "*");

        this.frontendPublicApiUrl =
                stringValue(properties, "frontend.publicApiUrl", "");

        /*
         * In-app Copilot
         */
        this.copilotEnabled =
                booleanValue(properties, "copilot.enabled", false);

        this.copilotRetentionDays =
                positiveInt(properties, "copilot.retentionDays", 30);

        this.copilotMaxMessageChars =
                positiveInt(properties, "copilot.maxMessageChars", 4000);

        this.copilotMaxContextTokens =
                positiveInt(properties, "copilot.maxContextTokens", 8000);

        this.copilotMaxOutputTokens =
                positiveInt(properties, "copilot.maxOutputTokens", 800);

        this.copilotActionTtlSeconds =
                positiveInt(properties, "copilot.actionTtlSeconds", 600);

        this.copilotMaxConcurrentRequests =
                positiveInt(properties, "copilot.maxConcurrentRequests", 2);

        /*
         * HTTPS
         */
        this.httpsEnabled =
                booleanValue(properties, "https.enabled", false);

        this.httpsDomainName = httpsEnabled
                ? requiredHostname(properties, "https.domainName")
                : "";

        this.httpsCertificateArn = httpsEnabled
                ? certificateArn(
                        properties,
                        "https.certificateArn",
                        awsAccount,
                        awsRegion)
                : "";

        /*
         * Email / SES
         */
        this.emailNotificationsEnabled =
                booleanValue(properties, "notification.email.enabled", false);

        this.emailProvider = emailNotificationsEnabled
                ? requiredString(
                        properties,
                        "notification.email.provider")
                        .toLowerCase()
                : "";

        this.emailSender = emailNotificationsEnabled
                ? emailAddress(
                        properties,
                        "notification.email.sender")
                : "";

        this.emailRegion = emailNotificationsEnabled
                ? requiredString(
                        properties,
                        "notification.email.region")
                : "";

        this.emailIdentityType = emailNotificationsEnabled
                ? emailIdentityType(properties)
                : "";

        this.emailDomain =
                emailNotificationsEnabled
                        && "domain".equals(emailIdentityType)
                ? requiredHostname(
                        properties,
                        "notification.email.domain")
                : "";

        if (emailNotificationsEnabled && !"ses".equals(emailProvider)) {
            throw new IllegalArgumentException(
                    "notification.email.provider must be ses.");
        }

        if (emailNotificationsEnabled
                && "domain".equals(emailIdentityType)
                && !emailSender
                        .toLowerCase()
                        .endsWith("@" + emailDomain.toLowerCase())) {

            throw new IllegalArgumentException(
                    "notification.email.sender must belong to "
                            + "notification.email.domain.");
        }

        /*
         * Database
         */
        this.rdsRemovalPolicy =
                removalPolicy(
                        stringValue(
                                properties,
                                "database.removalPolicy",
                                "snapshot"));

        this.databaseBackupRetentionDays =
                nonNegativeInt(
                        properties,
                        "database.backupRetentionDays",
                        1);

        /*
         * Authentication
         */
        this.authJwtSecretArn =
                completeSecretArn(
                        properties,
                        "authJwtSecretArn");

        /*
         * Gemini
         */
        this.geminiEnabled =
                booleanValue(
                        properties,
                        "gemini.enabled",
                        false);

        this.geminiApiKeySecretArn = geminiEnabled
                ? completeSecretArn(
                        properties,
                        "geminiApiKeySecretArn")
                : "";

        /*
         * Application database mode
         */
        this.databaseMode =
                databaseMode(
                        stringValue(
                                properties,
                                "database.mode",
                                "managed"));

        this.externalDatabaseHost =
                databaseMode == DatabaseMode.EXTERNAL
                        ? requiredString(
                                properties,
                                "database.external.host")
                        : "";

        this.externalDatabasePort =
                databaseMode == DatabaseMode.EXTERNAL
                        ? portValue(
                                properties,
                                "database.external.port",
                                5432)
                        : 5432;

        this.externalDatabaseName =
                databaseMode == DatabaseMode.EXTERNAL
                        ? requiredString(
                                properties,
                                "database.external.name")
                        : "";

        this.externalDatabaseUsername =
                databaseMode == DatabaseMode.EXTERNAL
                        ? requiredString(
                                properties,
                                "database.external.username")
                        : "";

        this.externalDatabaseSecretArn =
                databaseMode == DatabaseMode.EXTERNAL
                        ? completeSecretArn(
                                properties,
                                "database.external.secretArn")
                        : "";

        this.externalDatabaseSslMode =
                databaseMode == DatabaseMode.EXTERNAL
                        ? sslMode(
                                properties,
                                "database.external.sslmode",
                                "require")
                        : "require";

        this.managedDatabaseSslMode =
                sslMode(
                        properties,
                        "database.managed.sslmode",
                        "require");
    }

    public static GeoLyseConfig load() {
        Properties properties = new Properties();

        try (Reader reader = Files.newBufferedReader(CONFIG_PATH)) {
            properties.load(reader);
        } catch (IOException exception) {
            throw new IllegalStateException(
                    "Unable to load "
                            + CONFIG_PATH.toAbsolutePath()
                            + ". Run CDK commands from the infra directory.",
                    exception);
        }

        return new GeoLyseConfig(properties);
    }

    public static GeoLyseConfig fromProperties(Properties properties) {
        return new GeoLyseConfig(properties);
    }

    public boolean servicesEnabled() {
        return servicesEnabled;
    }

    public String environmentName() {
        return environmentName;
    }

    public String awsAccount() {
        return awsAccount;
    }

    public String awsRegion() {
        return awsRegion;
    }

    public int apiDesiredCount() {
        return desiredCount(apiDesiredCount);
    }

    public int frontendDesiredCount() {
        return desiredCount(frontendDesiredCount);
    }

    public int prefectServerDesiredCount() {
        return desiredCount(prefectServerDesiredCount);
    }

    public int prefectWorkerDesiredCount() {
        return desiredCount(prefectWorkerDesiredCount);
    }

    public int apiCpu() {
        return apiCpu;
    }

    public int apiMemoryMiB() {
        return apiMemoryMiB;
    }

    public int frontendCpu() {
        return frontendCpu;
    }

    public int frontendMemoryMiB() {
        return frontendMemoryMiB;
    }

    public int prefectServerCpu() {
        return prefectServerCpu;
    }

    public int prefectServerMemoryMiB() {
        return prefectServerMemoryMiB;
    }

    public int prefectWorkerCpu() {
        return prefectWorkerCpu;
    }

    public int prefectWorkerMemoryMiB() {
        return prefectWorkerMemoryMiB;
    }

    public String geminiModel() {
        return geminiModel;
    }

    public String geminiInputUsdPerMillionTokens() {
        return geminiInputUsdPerMillionTokens;
    }

    public String geminiOutputUsdPerMillionTokens() {
        return geminiOutputUsdPerMillionTokens;
    }

    public String corsAllowedOrigins() {
        return corsAllowedOrigins;
    }

    public String frontendPublicApiUrl() {
        return frontendPublicApiUrl;
    }

    public boolean copilotEnabled() {
        return copilotEnabled;
    }

    public int copilotRetentionDays() {
        return copilotRetentionDays;
    }

    public int copilotMaxMessageChars() {
        return copilotMaxMessageChars;
    }

    public int copilotMaxContextTokens() {
        return copilotMaxContextTokens;
    }

    public int copilotMaxOutputTokens() {
        return copilotMaxOutputTokens;
    }

    public int copilotActionTtlSeconds() {
        return copilotActionTtlSeconds;
    }

    public int copilotMaxConcurrentRequests() {
        return copilotMaxConcurrentRequests;
    }

    public boolean httpsEnabled() {
        return httpsEnabled;
    }

    public String httpsDomainName() {
        return httpsDomainName;
    }

    public String httpsCertificateArn() {
        return httpsCertificateArn;
    }

    public boolean emailNotificationsEnabled() {
        return emailNotificationsEnabled;
    }

    public String emailProvider() {
        return emailProvider;
    }

    public String emailSender() {
        return emailSender;
    }

    public String emailRegion() {
        return emailRegion;
    }

    public String emailIdentityType() {
        return emailIdentityType;
    }

    public String emailDomain() {
        return emailDomain;
    }

    public RemovalPolicy rdsRemovalPolicy() {
        return rdsRemovalPolicy;
    }

    public int databaseBackupRetentionDays() {
        return databaseBackupRetentionDays;
    }

    public String authJwtSecretArn() {
        return authJwtSecretArn;
    }

    public boolean geminiEnabled() {
        return geminiEnabled;
    }

    public String geminiApiKeySecretArn() {
        return geminiApiKeySecretArn;
    }

    public boolean enableServiceAutoscaling() {
        return servicesEnabled;
    }

    public boolean usesExternalApplicationDatabase() {
        return databaseMode == DatabaseMode.EXTERNAL;
    }

    public String externalDatabaseHost() {
        return externalDatabaseHost;
    }

    public int externalDatabasePort() {
        return externalDatabasePort;
    }

    public String externalDatabaseName() {
        return externalDatabaseName;
    }

    public String externalDatabaseUsername() {
        return externalDatabaseUsername;
    }

    public String externalDatabaseSecretArn() {
        return externalDatabaseSecretArn;
    }

    public String externalDatabaseSslMode() {
        return externalDatabaseSslMode;
    }

    public String managedDatabaseSslMode() {
        return managedDatabaseSslMode;
    }

    private int desiredCount(int normalDesiredCount) {
        return servicesEnabled
                ? normalDesiredCount
                : 0;
    }

    private static String requiredString(
            Properties properties,
            String key) {

        String value = properties.getProperty(key);

        if (value == null || value.isBlank()) {
            throw new IllegalArgumentException(
                    "Missing required property: " + key);
        }

        return value.trim();
    }

    private static String completeSecretArn(
            Properties properties,
            String key) {

        String value = requiredString(properties, key);

        if (!value.matches(
                "^arn:[^:]+:secretsmanager:[^:]+:[0-9]{12}:secret:.+-[A-Za-z0-9]{6}$")) {

            throw new IllegalArgumentException(
                    key
                            + " must be a complete Secrets Manager ARN "
                            + "including the six-character suffix.");
        }

        return value;
    }

    private static String requiredHostname(
            Properties properties,
            String key) {

        String value =
                requiredString(properties, key)
                        .toLowerCase();

        if (value.contains("://")
                || value.contains("/")
                || value.contains(" ")) {

            throw new IllegalArgumentException(
                    key
                            + " must be a hostname without "
                            + "a protocol or path.");
        }

        return value;
    }

    private static String certificateArn(
            Properties properties,
            String key,
            String account,
            String region) {

        String value = requiredString(properties, key);

        if (!value.matches(
                "^arn:[^:]+:acm:"
                        + java.util.regex.Pattern.quote(region)
                        + ":"
                        + java.util.regex.Pattern.quote(account)
                        + ":certificate/[0-9a-fA-F-]+$")) {

            throw new IllegalArgumentException(
                    key
                            + " must be a complete ACM certificate ARN.");
        }

        return value;
    }

    private static String emailAddress(
            Properties properties,
            String key) {

        String value = requiredString(properties, key);

        if (!value.matches(
                "^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$")) {

            throw new IllegalArgumentException(
                    key
                            + " must be a valid email address.");
        }

        return value;
    }

    private static String emailIdentityType(
            Properties properties) {

        String value =
                stringValue(
                        properties,
                        "notification.email.identityType",
                        "email")
                        .toLowerCase();

        return switch (value) {
            case "email" -> "email";
            case "domain" -> "domain";

            default -> throw new IllegalArgumentException(
                    "Unsupported notification.email.identityType: "
                            + value
                            + ". Use email or domain.");
        };
    }

    private static String stringValue(
            Properties properties,
            String key,
            String defaultValue) {

        String value = properties.getProperty(key);

        return value == null
                ? defaultValue
                : value.trim();
    }

    private static int positiveInt(
            Properties properties,
            String key,
            int defaultValue) {

        int value =
                intValue(
                        properties,
                        key,
                        defaultValue);

        if (value <= 0) {
            throw new IllegalArgumentException(
                    key
                            + " must be greater than zero.");
        }

        return value;
    }

    private static int nonNegativeInt(
            Properties properties,
            String key,
            int defaultValue) {

        int value =
                intValue(
                        properties,
                        key,
                        defaultValue);

        if (value < 0) {
            throw new IllegalArgumentException(
                    key
                            + " must not be negative.");
        }

        return value;
    }

    private static int intValue(
            Properties properties,
            String key,
            int defaultValue) {

        String value =
                properties.getProperty(key);

        return value == null || value.isBlank()
                ? defaultValue
                : Integer.parseInt(value.trim());
    }

    private static int portValue(
            Properties properties,
            String key,
            int defaultValue) {

        int value =
                intValue(
                        properties,
                        key,
                        defaultValue);

        if (value < 1 || value > 65535) {
            throw new IllegalArgumentException(
                    key
                            + " must be between 1 and 65535.");
        }

        return value;
    }

    private static String sslMode(
            Properties properties,
            String key,
            String defaultValue) {

        String value =
                stringValue(
                        properties,
                        key,
                        defaultValue);

        if (!"require".equals(value)) {
            throw new IllegalArgumentException(
                    key
                            + " must be require.");
        }

        return value;
    }

    private static DatabaseMode databaseMode(String value) {
        return switch (value.trim().toLowerCase()) {
            case "managed" -> DatabaseMode.MANAGED;
            case "external" -> DatabaseMode.EXTERNAL;

            default -> throw new IllegalArgumentException(
                    "Unsupported database.mode: "
                            + value
                            + ". Use managed or external.");
        };
    }

    private static boolean booleanValue(
            Properties properties,
            String key,
            boolean defaultValue) {

        String value =
                properties.getProperty(key);

        return value == null || value.isBlank()
                ? defaultValue
                : Boolean.parseBoolean(value.trim());
    }

    private static RemovalPolicy removalPolicy(String value) {
        return switch (value.trim().toLowerCase()) {
            case "destroy" -> RemovalPolicy.DESTROY;
            case "retain" -> RemovalPolicy.RETAIN;
            case "snapshot" -> RemovalPolicy.SNAPSHOT;

            default -> throw new IllegalArgumentException(
                    "Unsupported database.removalPolicy: "
                            + value
                            + ". Use snapshot, retain, or destroy.");
        };
    }

    private enum DatabaseMode {
        MANAGED,
        EXTERNAL
    }
}
