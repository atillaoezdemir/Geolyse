package dev.geolyse.infra.constructs;

import dev.geolyse.infra.config.GeoLyseConfig;
import software.amazon.awscdk.services.ecs.FargateTaskDefinition;
import software.amazon.awscdk.services.iam.PolicyStatement;
import software.amazon.awscdk.services.ses.EmailIdentity;
import software.amazon.awscdk.services.ses.EmailIdentityProps;
import software.amazon.awscdk.services.ses.IEmailIdentity;
import software.amazon.awscdk.services.ses.Identity;
import software.constructs.Construct;

/** SES sender identity and least-privilege runtime grants for completion notifications. */
public final class SesConstruct extends Construct {
    private final IEmailIdentity senderIdentity;

    public SesConstruct(Construct scope, String id, GeoLyseConfig config) {
        super(scope, id);
        this.senderIdentity = EmailIdentity.Builder.create(this, "SenderIdentity")
                .identity(Identity.email(config.emailSender()))
                .build();
    }

    public void grantSendEmail(FargateTaskDefinition taskDefinition) {
        taskDefinition.getTaskRole().addToPrincipalPolicy(PolicyStatement.Builder.create()
                .actions(java.util.List.of("ses:SendEmail"))
                .resources(java.util.List.of(senderIdentity.getEmailIdentityArn()))
                .build());
    }

    public String sender() {
        return senderIdentity.getEmailIdentityName();
    }
}
