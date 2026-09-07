package dev.geolyse.infra.constructs;

import java.util.List;

import dev.geolyse.infra.config.GeoLyseConfig;
import software.amazon.awscdk.services.ec2.Peer;
import software.amazon.awscdk.services.ec2.Port;
import software.amazon.awscdk.services.ec2.SecurityGroup;
import software.amazon.awscdk.services.ec2.SubnetSelection;
import software.amazon.awscdk.services.ec2.Vpc;
import software.amazon.awscdk.services.ecs.FargateService;
import software.amazon.awscdk.services.elasticloadbalancingv2.ApplicationLoadBalancer;
import software.amazon.awscdk.services.elasticloadbalancingv2.ApplicationListenerRule;
import software.amazon.awscdk.services.elasticloadbalancingv2.ApplicationProtocol;
import software.amazon.awscdk.services.elasticloadbalancingv2.ApplicationTargetGroup;
import software.amazon.awscdk.services.elasticloadbalancingv2.ListenerAction;
import software.amazon.awscdk.services.elasticloadbalancingv2.ListenerCertificate;
import software.amazon.awscdk.services.elasticloadbalancingv2.ListenerCondition;
import software.amazon.awscdk.services.elasticloadbalancingv2.RedirectOptions;
import software.amazon.awscdk.services.elasticloadbalancingv2.SslPolicy;
import software.constructs.Construct;

public final class LoadBalancerConstruct extends Construct {
    private final SecurityGroup securityGroup;
    private final ApplicationLoadBalancer loadBalancer;

    public LoadBalancerConstruct(Construct scope, String id, LoadBalancerConstructProps props) {
        super(scope, id);

        this.securityGroup = SecurityGroup.Builder.create(this, "LoadBalancerSecurityGroup")
                .vpc(props.vpc())
                .allowAllOutbound(true)
                .description("Public HTTP access to GEOlyse frontend and API")
                .build();
        securityGroup.addIngressRule(Peer.anyIpv4(), Port.tcp(80), "HTTP from internet");
        if (props.config().httpsEnabled()) {
            securityGroup.addIngressRule(Peer.anyIpv4(), Port.tcp(443), "HTTPS from internet");
        }
        GeoLyseCdk.preserveLogicalId(securityGroup, "LoadBalancerSecurityGroup3036A0FC");

        props.backend().allowHttpFrom(securityGroup);
        props.frontend().allowHttpFrom(securityGroup);

        this.loadBalancer = ApplicationLoadBalancer.Builder.create(this, "PublicAlb")
                .vpc(props.vpc())
                .internetFacing(true)
                .securityGroup(securityGroup)
                .vpcSubnets(props.publicSubnets())
                .build();
        GeoLyseCdk.preserveLogicalId(loadBalancer, "PublicAlb84330974");

        ApplicationTargetGroup frontendTargets = ApplicationTargetGroup.Builder.create(this, "FrontendTargets")
                .vpc(props.vpc())
                .port(GeoLyseCdk.FRONTEND_PORT)
                .protocol(ApplicationProtocol.HTTP)
                .targets(List.of(props.frontend().service()))
                .healthCheck(software.amazon.awscdk.services.elasticloadbalancingv2.HealthCheck.builder()
                        .path("/")
                        .healthyHttpCodes("200-399")
                        .build())
                .build();
        GeoLyseCdk.preserveLogicalId(frontendTargets, "FrontendTargets6990B8B9");

        ApplicationTargetGroup apiTargets = ApplicationTargetGroup.Builder.create(this, "ApiTargets")
                .vpc(props.vpc())
                .port(GeoLyseCdk.API_PORT)
                .protocol(ApplicationProtocol.HTTP)
                .targets(List.of(props.backend().service()))
                .healthCheck(software.amazon.awscdk.services.elasticloadbalancingv2.HealthCheck.builder()
                        .path("/health/live")
                        .healthyHttpCodes("200")
                        .build())
                .build();
        GeoLyseCdk.preserveLogicalId(apiTargets, "ApiTargets1DEA05B3");

        var httpListener = loadBalancer.addListener("HttpListener",
                software.amazon.awscdk.services.elasticloadbalancingv2.BaseApplicationListenerProps
                        .builder()
                        .port(80)
                        .protocol(ApplicationProtocol.HTTP)
                        .defaultAction(props.config().httpsEnabled()
                                ? ListenerAction.redirect(RedirectOptions.builder()
                                        .protocol("HTTPS")
                                        .port("443")
                                        .host("#{host}")
                                        .path("/#{path}")
                                        .query("#{query}")
                                        .permanent(true)
                                        .build())
                                : ListenerAction.forward(List.of(frontendTargets)))
                        .build());
        GeoLyseCdk.preserveLogicalId(httpListener, "PublicAlbHttpListener347FBA68");

        var routingListener = httpListener;
        if (props.config().httpsEnabled()) {
            routingListener = loadBalancer.addListener("HttpsListener",
                    software.amazon.awscdk.services.elasticloadbalancingv2.BaseApplicationListenerProps
                            .builder()
                            .port(443)
                            .protocol(ApplicationProtocol.HTTPS)
                            .certificates(List.of(ListenerCertificate.fromArn(props.config().httpsCertificateArn())))
                            .sslPolicy(SslPolicy.RECOMMENDED_TLS)
                            .defaultAction(ListenerAction.forward(List.of(frontendTargets)))
                            .build());
        }

        ApplicationListenerRule primaryRule = ApplicationListenerRule.Builder.create(this, "ApiRoutesPrimaryRule")
                .listener(routingListener)
                .priority(10)
                .conditions(List.of(ListenerCondition.pathPatterns(List.of(
                        "/admin/ai-pipeline*",
                        "/auth*",
                        "/benchmarks*",
                        "/health*",
                        "/pipeline-runs*"))))
                .action(ListenerAction.forward(List.of(apiTargets)))
                .build();
        GeoLyseCdk.preserveLogicalId(primaryRule, "PublicAlbHttpListenerApiRoutesPrimaryRule723C7685");

        ApplicationListenerRule copilotRule = ApplicationListenerRule.Builder.create(this, "ApiRoutesCopilotRule")
                .listener(routingListener)
                .priority(15)
                .conditions(List.of(ListenerCondition.pathPatterns(List.of(
                        "/copilot*"))))
                .action(ListenerAction.forward(List.of(apiTargets)))
                .build();
        GeoLyseCdk.preserveLogicalId(copilotRule, "PublicAlbHttpListenerApiRoutesCopilotRuleA7C6E0E3");

        ApplicationListenerRule secondaryRule = ApplicationListenerRule.Builder.create(
                        this, "ApiRoutesSecondaryRule")
                .listener(routingListener)
                .priority(20)
                .conditions(List.of(ListenerCondition.pathPatterns(List.of(
                        "/pipelines*",
                        "/projects*",
                        "/reports*"))))
                .action(ListenerAction.forward(List.of(apiTargets)))
                .build();
        GeoLyseCdk.preserveLogicalId(secondaryRule, "PublicAlbHttpListenerApiRoutesSecondaryRule382EBE21");
    }

    public SecurityGroup securityGroup() {
        return securityGroup;
    }

    public ApplicationLoadBalancer loadBalancer() {
        return loadBalancer;
    }

    public String dnsName() {
        return loadBalancer.getLoadBalancerDnsName();
    }

    public record LoadBalancerConstructProps(
            Vpc vpc,
            SubnetSelection publicSubnets,
            BackendConstruct backend,
            FrontendConstruct frontend,
            GeoLyseConfig config) {
    }
}
