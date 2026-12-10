from aws_cdk import (
    CfnOutput,
    RemovalPolicy,
    Stack,
)
from aws_cdk import (
    aws_cloudfront as cloudfront,
)
from aws_cdk import (
    aws_cloudfront_origins as origins,
)
from aws_cdk import (
    aws_iam as iam,
)
from aws_cdk import (
    aws_s3 as s3,
)
from constructs import Construct


class StaticSiteStack(Stack):
    def __init__(
        self, scope: Construct, construct_id: str, github_repo: str, **kwargs
    ) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # TODO -> vars?
        index_html = "index.html"
        oidc_domain = "token.actions.githubusercontent.com"
        sts_audience = "sts.amazonaws.com"

        #######################################################################
        # 1. S3 Bucket for static hosting
        #
        # Cost: AWS Free Tier || 0,02 USD / month
        #######################################################################

        bucket = s3.Bucket(
            self,
            "WebsiteBucket",
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True,
        )

        #######################################################################
        # 2. Register Github OIDC Provider in AWS
        #######################################################################

        github_provider = iam.OpenIdConnectProvider(
            self,
            "GitHubOIDCProvider",  # REM: Will colide with more than 1 stack
            url=f"https://{oidc_domain}",
            client_ids=[sts_audience],
        )

        #######################################################################
        # 3. IAM role for this github repo only
        #######################################################################

        deploy_role = iam.Role(
            self,
            "GitHubActionsDeployRole",
            assumed_by=iam.WebIdentityPrincipal(
                github_provider.open_id_connect_provider_arn,
                conditions={
                    "StringEquals": {f"{oidc_domain}:aud": sts_audience},
                    "StringLike": {f"{oidc_domain}:sub": f"repo:{github_repo}:*"},
                },
            ),
        )

        #######################################################################
        # 4. IAM role is allowed to deploy into S3 bucket
        #######################################################################

        bucket.grant_write(deploy_role)
        bucket.grant_read_write(deploy_role)  # s3:ListBucket

        #######################################################################
        # 5. Allow github role to do cdk deployments
        #######################################################################

        deploy_role.add_to_policy(
            iam.PolicyStatement(
                actions=["sts:AssumeRole"],
                resources=[f"arn:aws:iam::{self.account}:role/cdk-*"],
            )
        )

        #######################################################################
        # 6. CloudFront with HTTPS
        #
        # Cost: 1 TB data transfer and 10.000.000 requests / month
        #######################################################################

        distribution = cloudfront.Distribution(
            self,
            "SiteDistribution",
            default_root_object=index_html,
            default_behavior=cloudfront.BehaviorOptions(
                origin=origins.S3BucketOrigin.with_origin_access_control(bucket),
                viewer_protocol_policy=cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
            ),
        )

        #######################################################################
        # 7. Allow github role to flush the cash
        #######################################################################

        distribution.grant_create_invalidation(deploy_role)

        #######################################################################
        # 8. Outputs for github configuration
        #######################################################################

        CfnOutput(self, "BucketName", value=bucket.bucket_name)
        CfnOutput(self, "RoleArn", value=deploy_role.role_arn)
        CfnOutput(self, "DistributionId", value=distribution.distribution_id)
        CfnOutput(
            self, "WebsiteURL", value=f"https://{distribution.distribution_domain_name}"
        )
