package dev.geolyse.infra.constructs;

import java.util.List;

import software.amazon.awscdk.services.ec2.SubnetConfiguration;
import software.amazon.awscdk.services.ec2.SubnetSelection;
import software.amazon.awscdk.services.ec2.SubnetType;
import software.amazon.awscdk.services.ec2.Vpc;
import software.amazon.awscdk.services.ecs.CloudMapNamespaceOptions;
import software.amazon.awscdk.services.ecs.Cluster;
import software.amazon.awscdk.services.ecs.ContainerInsights;
import software.constructs.Construct;

public final class NetworkConstruct extends Construct {
    private final Vpc vpc;
    private final Cluster cluster;
    private final SubnetSelection publicSubnets;
    private final SubnetSelection databaseSubnets;

    public NetworkConstruct(Construct scope, String id) {
        super(scope, id);

        this.vpc = Vpc.Builder.create(this, "Vpc")
                .maxAzs(2)
                .natGateways(0)
                .subnetConfiguration(List.of(
                        SubnetConfiguration.builder()
                                .name("public")
                                .subnetType(SubnetType.PUBLIC)
                                .cidrMask(24)
                                .build(),
                        SubnetConfiguration.builder()
                                .name("database")
                                .subnetType(SubnetType.PRIVATE_ISOLATED)
                                .cidrMask(28)
                                .build()))
                .build();
        preserveVpcLogicalIds();

        this.publicSubnets = SubnetSelection.builder().subnetType(SubnetType.PUBLIC).build();
        this.databaseSubnets = SubnetSelection.builder().subnetType(SubnetType.PRIVATE_ISOLATED).build();

        this.cluster = Cluster.Builder.create(this, "Cluster")
                .vpc(vpc)
                .containerInsightsV2(ContainerInsights.DISABLED)
                .defaultCloudMapNamespace(CloudMapNamespaceOptions.builder()
                        .name(GeoLyseCdk.SERVICE_NAMESPACE)
                        .build())
                .build();
        GeoLyseCdk.preserveLogicalId(cluster, "ClusterEB0386A7");
        GeoLyseCdk.preserveChildLogicalId(
                cluster, "DefaultServiceDiscoveryNamespace", "ClusterDefaultServiceDiscoveryNamespaceC336F9B4");
    }

    public Vpc vpc() {
        return vpc;
    }

    public Cluster cluster() {
        return cluster;
    }

    public SubnetSelection publicSubnets() {
        return publicSubnets;
    }

    public SubnetSelection databaseSubnets() {
        return databaseSubnets;
    }

    public List<String> publicSubnetIds() {
        return vpc.getPublicSubnets().stream().map(subnet -> subnet.getSubnetId()).toList();
    }

    private void preserveVpcLogicalIds() {
        GeoLyseCdk.preserveLogicalId(vpc, "Vpc8378EB38");
        preserveSubnet("publicSubnet1", "VpcpublicSubnet1Subnet2BB74ED7",
                "VpcpublicSubnet1RouteTable15C15F8E",
                "VpcpublicSubnet1RouteTableAssociation4E83B6E4",
                "VpcpublicSubnet1DefaultRouteB88F9E93");
        preserveSubnet("publicSubnet2", "VpcpublicSubnet2SubnetE34B022A",
                "VpcpublicSubnet2RouteTableC5A6DF77",
                "VpcpublicSubnet2RouteTableAssociationCCE257FF",
                "VpcpublicSubnet2DefaultRoute732F0BEB");
        preserveSubnet("databaseSubnet1", "VpcdatabaseSubnet1SubnetD53A427B",
                "VpcdatabaseSubnet1RouteTableF3B572E4",
                "VpcdatabaseSubnet1RouteTableAssociationEE6CA36B",
                null);
        preserveSubnet("databaseSubnet2", "VpcdatabaseSubnet2Subnet75663D63",
                "VpcdatabaseSubnet2RouteTable1E50BD8E",
                "VpcdatabaseSubnet2RouteTableAssociationCADBAF9A",
                null);
        GeoLyseCdk.preserveChildLogicalId(vpc, "IGW", "VpcIGWD7BA715C");
        GeoLyseCdk.preserveChildLogicalId(vpc, "VPCGW", "VpcVPCGWBF912B6E");
    }

    private void preserveSubnet(
            String subnetId,
            String subnetLogicalId,
            String routeTableLogicalId,
            String associationLogicalId,
            String defaultRouteLogicalId) {
        Construct subnet = (Construct) vpc.getNode().findChild(subnetId);
        GeoLyseCdk.preserveLogicalId(subnet, subnetLogicalId);
        GeoLyseCdk.preserveChildLogicalId(subnet, "RouteTable", routeTableLogicalId);
        GeoLyseCdk.preserveChildLogicalId(subnet, "RouteTableAssociation", associationLogicalId);
        if (defaultRouteLogicalId != null) {
            GeoLyseCdk.preserveChildLogicalId(subnet, "DefaultRoute", defaultRouteLogicalId);
        }
    }
}
