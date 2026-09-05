package dev.geolyse.infra;

import software.amazon.awscdk.App;
import software.amazon.awscdk.Environment;
import software.amazon.awscdk.StackProps;

import dev.geolyse.infra.config.GeoLyseConfig;

public final class GeoLyseInfraApp {
    private GeoLyseInfraApp() {
    }

    public static void main(final String[] args) {
        App app = new App();
        GeoLyseConfig config = GeoLyseConfig.load();

        new GeoLyseStack(
                app,
                "GeoLyseStack",
                StackProps.builder()
                        .env(Environment.builder()
                                .account(config.awsAccount())
                                .region(config.awsRegion())
                                .build())
                        .build());

        app.synth();
    }
}
