package dev.geolyse.infra.constructs;

import java.util.List;
import java.util.Map;

import dev.geolyse.infra.config.GeoLyseConfig;
import software.amazon.awscdk.services.ecr.assets.DockerImageAsset;
import software.amazon.awscdk.services.ecr.assets.Platform;
import software.constructs.Construct;

public final class ContainerImagesConstruct extends Construct {
    private final DockerImageAsset applicationImage;
    private final DockerImageAsset frontendImage;

    public ContainerImagesConstruct(Construct scope, String id, GeoLyseConfig config) {
        super(scope, id);

        this.applicationImage = DockerImageAsset.Builder.create(this, "ApplicationImage")
                .directory("..")
                .file("Dockerfile")
                .platform(Platform.LINUX_AMD64)
                .exclude(List.of(
                        ".git",
                        ".codex",
                        ".agents",
                        ".env",
                        ".env.*",
                        "**/.env",
                        "**/.env.*",
                        ".idea",
                        ".vscode",
                        ".pytest_cache",
                        ".mypy_cache",
                        ".ruff_cache",
                        "**/__pycache__",
                        "**/*.pyc",
                        "infra/cdk.out",
                        "infra/target",
                        "frontend/geoAnalysis/.next",
                        "frontend/geoAnalysis/node_modules"))
                .build();

        this.frontendImage = DockerImageAsset.Builder.create(this, "FrontendImage")
                .directory("../frontend/geoAnalysis")
                .file("Dockerfile.aws")
                .platform(Platform.LINUX_AMD64)
                .buildArgs(Map.of(
                        "NEXT_PUBLIC_API_URL",
                        config.frontendPublicApiUrl()))
                .exclude(List.of(
                        ".next",
                        "node_modules",
                        ".env",
                        ".env.*",
                        "**/.env",
                        "**/.env.*"))
                .build();
    }

    public DockerImageAsset applicationImage() {
        return applicationImage;
    }

    public DockerImageAsset frontendImage() {
        return frontendImage;
    }
}