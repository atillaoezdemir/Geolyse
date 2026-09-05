package dev.geolyse.infra;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import java.util.Map;
import java.util.Properties;

import dev.geolyse.infra.config.GeoLyseConfig;
import org.junit.jupiter.api.Test;

import software.amazon.awscdk.App;
import software.amazon.awscdk.assertions.Template;

class GeoLyseStackTest {
    @Test
    void stackCanBeConstructedWithoutCdkSecretContexts() {
        GeoLyseStack stack = new GeoLyseStack(new App(), "TestStack", null, config(true));

        assertNotNull(stack);
    }

    @Test
    void disabledServicesRemainStoppedAndDoNotCreateAutoscaling() {
        Template template = Template.fromStack(new GeoLyseStack(new App(), "TestStack", null, config(false)));

        assertDesiredCount(template, "ApiServiceC9037CF0", 0);
        assertDesiredCount(template, "FrontendServiceBC94BA93", 0);
        assertDesiredCount(template, "PrefectServerService14021916", 0);
        assertDesiredCount(template, "PrefectWorkerServiceC8D7BD95", 0);
        template.resourceCountIs("AWS::ApplicationAutoScaling::ScalableTarget", 0);
        template.resourceCountIs("AWS::ApplicationAutoScaling::ScalingPolicy", 0);
    }

    @Test
    void enabledServicesUseConfiguredCountsAndAutoscaling() {
        Template template = Template.fromStack(new GeoLyseStack(new App(), "TestStack", null, config(true)));

        assertDesiredCount(template, "ApiServiceC9037CF0", 1);
        assertDesiredCount(template, "FrontendServiceBC94BA93", 1);
        assertDesiredCount(template, "PrefectServerService14021916", 1);
        assertDesiredCount(template, "PrefectWorkerServiceC8D7BD95", 1);
        template.resourceCountIs("AWS::ApplicationAutoScaling::ScalableTarget", 2);
        template.resourceCountIs("AWS::ApplicationAutoScaling::ScalingPolicy", 2);
    }

    @Test
    void externalApplicationDatabaseIsUsedOnlyByApiWorkerAndMigration() {
        Template template = Template.fromStack(new GeoLyseStack(new App(), "TestStack", null, externalConfig()));

        assertTaskEnvironment(template, "ApiContainer", "DB_HOST", "external.example.internal");
        assertTaskEnvironment(template, "PrefectWorkerContainer", "DB_NAME", "application_db");
        assertTaskEnvironment(template, "MigrationContainer", "DB_USERNAME", "application_user");
        assertTaskEnvironment(template, "PrefectServerContainer", "DB_NAME", "prefect");
        assertTaskEnvironment(template, "PrefectDatabaseInitContainer", "APP_DB_NAME", "geolyse");
    }

    @Test
    void httpsUsesTheExistingAlbWithRedirectAndHttpsApiRules() {
        Template template = Template.fromStack(new GeoLyseStack(new App(), "TestStack", null, httpsConfig()));

        Map<String, Object> httpListener = listenerForPort(template, 80);
        Map<String, Object> httpAction = firstDefaultAction(httpListener);
        Map<String, Object> redirect = properties(httpAction, "RedirectConfig");
        assertEquals("HTTPS", redirect.get("Protocol"));
        assertEquals("443", redirect.get("Port"));
        assertEquals("HTTP_301", redirect.get("StatusCode"));
        assertEquals("#{host}", redirect.get("Host"));
        assertEquals("/#{path}", redirect.get("Path"));
        assertEquals("#{query}", redirect.get("Query"));

        Map<String, Object> httpsListener = listenerForPort(template, 443);
        assertEquals("HTTPS", httpsListener.get("Protocol"));
        List<Map<String, Object>> certificates = list(httpsListener, "Certificates");
        assertEquals("arn:aws:acm:eu-central-1:123456789012:certificate/11111111-1111-1111-1111-111111111111",
                certificates.get(0).get("CertificateArn"));

        boolean httpsIngress = template.findResources("AWS::EC2::SecurityGroup").values().stream()
                .map(resource -> properties((Object) resource))
                .flatMap(group -> list(group, "SecurityGroupIngress").stream())
                .anyMatch(ingress -> Integer.valueOf(443).equals(ingress.get("FromPort"))
                        && Integer.valueOf(443).equals(ingress.get("ToPort")));
        assertEquals(true, httpsIngress);

        String httpsListenerLogicalId = listenerLogicalIdForPort(template, 443);
        for (Object rule : template.findResources("AWS::ElasticLoadBalancingV2::ListenerRule").values()) {
            Map<String, Object> listenerArn = properties(properties(rule), "ListenerArn");
            assertEquals(httpsListenerLogicalId, listenerArn.get("Ref"));
        }
    }

    @Test
    void httpsRequiresAHostnameAndCertificateArn() {
        Properties properties = baseProperties(true);
        properties.setProperty("https.enabled", "true");

        assertThrows(IllegalArgumentException.class, () -> GeoLyseConfig.fromProperties(properties));
    }

    private static GeoLyseConfig config(boolean servicesEnabled) {
        return GeoLyseConfig.fromProperties(baseProperties(servicesEnabled));
    }

    private static GeoLyseConfig externalConfig() {
        Properties properties = baseProperties(true);
        properties.setProperty("database.mode", "external");
        properties.setProperty("database.external.host", "external.example.internal");
        properties.setProperty("database.external.port", "5432");
        properties.setProperty("database.external.name", "application_db");
        properties.setProperty("database.external.username", "application_user");
        properties.setProperty("database.external.secretArn",
                "arn:aws:secretsmanager:eu-central-1:123456789012:secret:geolyse/external-app-db-AbCd12");
        properties.setProperty("database.external.sslmode", "require");
        return GeoLyseConfig.fromProperties(properties);
    }

    private static GeoLyseConfig httpsConfig() {
        Properties properties = baseProperties(true);
        properties.setProperty("https.enabled", "true");
        properties.setProperty("https.domainName", "geolyse.example.de");
        properties.setProperty("https.certificateArn",
                "arn:aws:acm:eu-central-1:123456789012:certificate/11111111-1111-1111-1111-111111111111");
        return GeoLyseConfig.fromProperties(properties);
    }

    private static Properties baseProperties(boolean servicesEnabled) {
        Properties properties = new Properties();
        properties.setProperty("services.enabled", Boolean.toString(servicesEnabled));
        properties.setProperty("aws.account", "123456789012");
        properties.setProperty("aws.region", "eu-central-1");
        properties.setProperty("authJwtSecretArn",
                "arn:aws:secretsmanager:eu-central-1:123456789012:secret:geolyse/auth-jwt-secret-AbCd12");
        return properties;
    }

    @SuppressWarnings("unchecked")
    private static Map<String, Object> listenerForPort(Template template, int port) {
        return template.findResources("AWS::ElasticLoadBalancingV2::Listener").values().stream()
                .map(GeoLyseStackTest::properties)
                .filter(listener -> Integer.valueOf(port).equals(listener.get("Port")))
                .findFirst()
                .orElseThrow(() -> new AssertionError("Missing listener on port " + port));
    }

    @SuppressWarnings("unchecked")
    private static String listenerLogicalIdForPort(Template template, int port) {
        return template.findResources("AWS::ElasticLoadBalancingV2::Listener").entrySet().stream()
                .filter(entry -> Integer.valueOf(port).equals(properties((Object) entry.getValue()).get("Port")))
                .map(Map.Entry::getKey)
                .findFirst()
                .orElseThrow(() -> new AssertionError("Missing listener on port " + port));
    }

    @SuppressWarnings("unchecked")
    private static Map<String, Object> firstDefaultAction(Map<String, Object> listener) {
        return ((List<Map<String, Object>>) listener.get("DefaultActions")).get(0);
    }

    @SuppressWarnings("unchecked")
    private static Map<String, Object> properties(Object resource) {
        return (Map<String, Object>) ((Map<String, Object>) resource).get("Properties");
    }

    @SuppressWarnings("unchecked")
    private static Map<String, Object> properties(Map<String, Object> source, String key) {
        return (Map<String, Object>) source.get(key);
    }

    @SuppressWarnings("unchecked")
    private static List<Map<String, Object>> list(Map<String, Object> source, String key) {
        Object value = source.get(key);
        return value == null ? List.of() : (List<Map<String, Object>>) value;
    }

    @SuppressWarnings("unchecked")
    private static void assertTaskEnvironment(Template template, String containerName, String name, String expected) {
        for (Object taskDefinition : template.findResources("AWS::ECS::TaskDefinition").values()) {
            Map<String, Object> properties = (Map<String, Object>) ((Map<String, Object>) taskDefinition)
                    .get("Properties");
            for (Map<String, Object> container : (Iterable<Map<String, Object>>) properties.get("ContainerDefinitions")) {
                if (!containerName.equals(container.get("Name"))) {
                    continue;
                }
                for (Map<String, Object> value : (Iterable<Map<String, Object>>) container.get("Environment")) {
                    if (name.equals(value.get("Name"))) {
                        assertEquals(expected, value.get("Value"));
                        return;
                    }
                }
            }
        }
        throw new AssertionError("Missing environment variable " + name + " for " + containerName);
    }

    @SuppressWarnings("unchecked")
    private static void assertDesiredCount(Template template, String logicalId, int desiredCount) {
        Map<String, Object> service = (Map<String, Object>) template.findResources("AWS::ECS::Service")
                .get(logicalId);
        Map<String, Object> properties = (Map<String, Object>) service.get("Properties");
        assertEquals(desiredCount, properties.get("DesiredCount"));
    }
}
