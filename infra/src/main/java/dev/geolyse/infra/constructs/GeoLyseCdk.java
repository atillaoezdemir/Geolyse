package dev.geolyse.infra.constructs;

import software.amazon.awscdk.CfnResource;
import software.constructs.Construct;

final class GeoLyseCdk {
    static final int API_PORT = 8000;
    static final int FRONTEND_PORT = 3000;
    static final int PREFECT_PORT = 4200;
    static final int POSTGRES_PORT = 5432;
    static final String SERVICE_NAMESPACE = "geolyse.local";
    static final String DB_USERNAME = "geolyse_admin";
    static final String APP_DB_NAME = "geolyse";
    static final String PREFECT_DB_NAME = "prefect";

    private GeoLyseCdk() {
    }

    static void preserveLogicalId(Construct construct, String logicalId) {
        if (construct instanceof CfnResource resource) {
            resource.overrideLogicalId(logicalId);
            return;
        }
        Object defaultChild = construct.getNode().getDefaultChild();
        if (defaultChild instanceof CfnResource resource) {
            resource.overrideLogicalId(logicalId);
            return;
        }
        throw new IllegalArgumentException(
                "Construct " + construct.getNode().getPath() + " has no CfnResource default child.");
    }

    static void preserveChildLogicalId(Construct scope, String childId, String logicalId) {
        preserveLogicalId((Construct) scope.getNode().findChild(childId), logicalId);
    }

    static String titleCase(String input) {
        StringBuilder builder = new StringBuilder();
        boolean capitalizeNext = true;
        for (char ch : input.toCharArray()) {
            if (!Character.isLetterOrDigit(ch)) {
                capitalizeNext = true;
                continue;
            }
            builder.append(capitalizeNext ? Character.toUpperCase(ch) : ch);
            capitalizeNext = false;
        }
        return builder.toString();
    }
}
