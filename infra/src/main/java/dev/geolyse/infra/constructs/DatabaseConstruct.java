package dev.geolyse.infra.constructs;

import java.util.List;

import dev.geolyse.infra.config.GeoLyseConfig;
import software.amazon.awscdk.Duration;
import software.amazon.awscdk.services.ec2.InstanceClass;
import software.amazon.awscdk.services.ec2.InstanceSize;
import software.amazon.awscdk.services.ec2.InstanceType;
import software.amazon.awscdk.services.ec2.Port;
import software.amazon.awscdk.services.ec2.SecurityGroup;
import software.amazon.awscdk.services.ec2.Vpc;
import software.amazon.awscdk.services.rds.Credentials;
import software.amazon.awscdk.services.rds.DatabaseInstance;
import software.amazon.awscdk.services.rds.DatabaseInstanceEngine;
import software.amazon.awscdk.services.rds.PostgresEngineVersion;
import software.amazon.awscdk.services.rds.PostgresInstanceEngineProps;
import software.amazon.awscdk.services.secretsmanager.ISecret;
import software.constructs.Construct;

public final class DatabaseConstruct extends Construct {
    private static final String URI_UNSAFE_PASSWORD_CHARS = " %+~`#$&*()|[]{}:;<>?!'/@\"\\,=";

    private final SecurityGroup securityGroup;
    private final DatabaseInstance database;
    private final ISecret credentialsSecret;

    public DatabaseConstruct(Construct scope, String id, DatabaseConstructProps props) {
        super(scope, id);

        this.securityGroup = SecurityGroup.Builder.create(this, "DatabaseSecurityGroup")
                .vpc(props.vpc())
                .allowAllOutbound(true)
                .build();
        GeoLyseCdk.preserveLogicalId(securityGroup, "DatabaseSecurityGroup7319C0F6");

        this.database = DatabaseInstance.Builder.create(this, "Postgres")
                .engine(DatabaseInstanceEngine.postgres(PostgresInstanceEngineProps.builder()
                        .version(PostgresEngineVersion.VER_16)
                        .build()))
                .instanceType(InstanceType.of(InstanceClass.T4G, InstanceSize.MICRO))
                .vpc(props.vpc())
                .vpcSubnets(props.databaseSubnets())
                .securityGroups(List.of(securityGroup))
                .credentials(Credentials.fromGeneratedSecret(
                        GeoLyseCdk.DB_USERNAME,
                        software.amazon.awscdk.services.rds.CredentialsBaseOptions.builder()
                                .excludeCharacters(URI_UNSAFE_PASSWORD_CHARS)
                                .build()))
                .databaseName(GeoLyseCdk.APP_DB_NAME)
                .allocatedStorage(20)
                .maxAllocatedStorage(20)
                .multiAz(false)
                .backupRetention(Duration.days(props.config().databaseBackupRetentionDays()))
                .deletionProtection(false)
                .storageEncrypted(true)
                .removalPolicy(props.config().rdsRemovalPolicy())
                .build();
        preserveDatabaseLogicalIds();

        this.credentialsSecret = java.util.Objects.requireNonNull(
                database.getSecret(), "RDS generated credentials secret is required");
    }

    public DatabaseInstance database() {
        return database;
    }

    public ISecret credentialsSecret() {
        return credentialsSecret;
    }

    public SecurityGroup securityGroup() {
        return securityGroup;
    }

    public String endpointAddress() {
        return database.getDbInstanceEndpointAddress();
    }

    public DatabaseConnection connection(String databaseName, String sslMode) {
        return new DatabaseConnection(
                endpointAddress(),
                GeoLyseCdk.POSTGRES_PORT,
                databaseName,
                GeoLyseCdk.DB_USERNAME,
                sslMode,
                credentialsSecret);
    }

    public DatabaseConnection managedApplicationConnection(String sslMode) {
        return connection(GeoLyseCdk.APP_DB_NAME, sslMode);
    }

    public DatabaseConnection prefectConnection(String sslMode) {
        return connection(GeoLyseCdk.PREFECT_DB_NAME, sslMode);
    }

    public void allowDatabaseAccessFrom(SecurityGroup source, String description) {
        securityGroup.addIngressRule(source, Port.tcp(GeoLyseCdk.POSTGRES_PORT), description);
    }

    private void preserveDatabaseLogicalIds() {
        GeoLyseCdk.preserveLogicalId(database, "Postgres9DC8BB04");
        GeoLyseCdk.preserveChildLogicalId(database, "SubnetGroup", "PostgresSubnetGroup9F8A4D6E");
        Construct secret = (Construct) database.getNode().findChild("Secret");
        GeoLyseCdk.preserveLogicalId(
                secret, "GeoLyseStackPostgresSecretC1CC255F3fdaad7efa858a3daf9490cf0a702aeb");
        GeoLyseCdk.preserveChildLogicalId(secret, "Attachment", "PostgresSecretAttachment75CD6F6F");
    }

    public record DatabaseConstructProps(Vpc vpc, software.amazon.awscdk.services.ec2.SubnetSelection databaseSubnets,
                                         GeoLyseConfig config) {
    }
}
