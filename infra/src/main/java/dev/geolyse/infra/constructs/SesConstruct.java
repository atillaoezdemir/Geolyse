package dev.geolyse.infra.constructs;

import dev.geolyse.infra.config.GeoLyseConfig;
import java.util.List;
import software.amazon.awscdk.services.ecs.FargateTaskDefinition;
import software.amazon.awscdk.services.iam.PolicyStatement;
import software.amazon.awscdk.services.ses.EmailIdentity;
import software.amazon.awscdk.services.ses.IEmailIdentity;
import software.amazon.awscdk.services.ses.Identity;
import software.constructs.Construct;

/**
 * SES identities and least-privilege runtime grants for
 * pipeline completion email notifications.
 *
 * <p>The application sender address and SES infrastructure identity
 * are intentionally kept separate:
 *
 * <ul>
 *   <li>Application sender: thws@geolyse.site</li>
 *   <li>Target SES domain identity: geolyse.site</li>
 * </ul>
 *
 * <p>During the domain-identity migration, the existing verified
 * email identity is kept so email delivery continues to work while
 * the domain identity is being verified through DNS/DKIM.
 */
public final class SesConstruct extends Construct {

    /**
     * Existing verified individual email identity.
     *
     * IMPORTANT:
     * Keep the construct ID "SenderIdentity" unchanged because this
     * preserves the existing CloudFormation logical resource.
     */
    private final IEmailIdentity emailIdentity;

    /**
     * Target domain identity.
     *
     * Present only when notification.email.identityType=domain.
     */
    private final IEmailIdentity domainIdentity;

    /**
     * Actual FromEmailAddress used by the application.
     *
     * Example:
     * thws@geolyse.site
     */
    private final String sender;

    public SesConstruct(
            Construct scope,
            String id,
            GeoLyseConfig config) {

        super(scope, id);

        this.sender = config.emailSender();

        /*
         * Preserve the already verified individual email identity.
         *
         * DO NOT rename "SenderIdentity".
         *
         * The existing CloudFormation resource currently represents:
         *
         * thws@geolyse.site
         */
        this.emailIdentity = EmailIdentity.Builder
                .create(this, "SenderIdentity")
                .identity(Identity.email(config.emailSender()))
                .build();

        /*
         * When domain mode is enabled, provision the domain identity
         * in parallel with the existing verified email identity.
         *
         * This will create:
         *
         * geolyse.site
         *
         * It must later be verified using the SES Easy DKIM
         * CNAME records in Spaceship DNS.
         */
        if ("domain".equals(config.emailIdentityType())) {
            this.domainIdentity = EmailIdentity.Builder
                    .create(this, "DomainIdentity")
                    .identity(Identity.domain(config.emailDomain()))
                    .build();
        } else {
            this.domainIdentity = null;
        }
    }

    /**
     * Grants runtime SES access to the Prefect Worker Task Role.
     *
     * PHASE A:
     *
     * Continue granting access to the already verified individual
     * email identity while the new domain identity is being verified.
     *
     * After geolyse.site reaches:
     *
     * VerificationStatus = SUCCESS
     * VerifiedForSendingStatus = true
     * DKIM Status = SUCCESS
     *
     * this grant can safely be switched to domainIdentity.
     */
    public void grantSendEmail(
            FargateTaskDefinition taskDefinition) {

        taskDefinition
                .getTaskRole()
                .addToPrincipalPolicy(
                        PolicyStatement.Builder
                                .create()
                                .actions(List.of("ses:SendEmail"))
                                .resources(List.of(
                                        emailIdentity.getEmailIdentityArn()
                                ))
                                .build()
                );
    }

    /**
     * Actual From address used by AwsSesEmailService.
     *
     * This remains:
     *
     * thws@geolyse.site
     *
     * even after the SES infrastructure identity becomes
     * geolyse.site.
     */
    public String sender() {
        return sender;
    }

    /**
     * Existing individual email identity.
     */
    public IEmailIdentity emailIdentity() {
        return emailIdentity;
    }

    /**
     * Target domain identity.
     *
     * Null when notification.email.identityType=email.
     */
    public IEmailIdentity domainIdentity() {
        return domainIdentity;
    }

    /**
     * Currently active identity used for runtime sending permissions.
     *
     * During Phase A this intentionally remains the verified
     * individual email identity.
     */
    public IEmailIdentity identity() {
        return emailIdentity;
    }
}