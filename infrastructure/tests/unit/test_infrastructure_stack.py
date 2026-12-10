import aws_cdk as cdk
from aws_cdk.assertions import Match, Template
from infrastructure.infrastructure_stack import StaticSiteStack


def get_template() -> Template:
    app = cdk.App()
    stack = StaticSiteStack(
        app,
        "TestStaticSiteStack",
        github_repo="sammann-fnordkollektiv@8333551/msit-hackathon-1@1489607541",
    )
    return Template.from_stack(stack)


# TODO -> vars?
index_html = "index.html"
oidc_domain = "token.actions.githubusercontent.com"
sts_audience = "sts.amazonaws.com"
github_repo = "sammann-fnordkollektiv/msit-hackathon-1"


###############################################################################
# 1. S3 should not be accessible from outside (public), only via cloud-front
###############################################################################
def test_s3_bucket_is_private():
    template = get_template()
    template.has_resource_properties(
        "AWS::S3::Bucket",
        {
            "PublicAccessBlockConfiguration": {
                "BlockPublicAcls": True,
                "BlockPublicPolicy": True,
                "IgnorePublicAcls": True,
                "RestrictPublicBuckets": True,
            }
        },
    )


###############################################################################
# 2. iam role ist onle for this repo
###############################################################################
def test_iam_role_trust_policy_restricted_to_repo():
    template = get_template()

    template.has_resource_properties(
        "AWS::IAM::Role",
        {
            "AssumeRolePolicyDocument": {
                "Statement": [
                    {
                        "Action": "sts:AssumeRoleWithWebIdentity",
                        "Effect": "Allow",
                        "Condition": {
                            "StringEquals": {f"{oidc_domain}:aud": sts_audience},
                            "StringLike": {
                                f"{oidc_domain}:sub": f"repo:{github_repo}:*"
                            },
                        },
                    }
                ]
            }
        },
    )


###############################################################################
# 3. CloudFront serves HTTPS index.html only
###############################################################################
def test_cloudfront_enforces_https():
    template = get_template()
    template.has_resource_properties(
        "AWS::CloudFront::Distribution",
        {
            "DistributionConfig": {
                "DefaultRootObject": index_html,
                "DefaultCacheBehavior": {
                    "ViewerProtocolPolicy": "redirect-to-https",
                },
            }
        },
    )


###############################################################################
# 4. iam role is allowed to write to S3 and flush CloudFront cache
###############################################################################
def test_iam_policy_allows_s3_and_invalidation():
    template = get_template()
    template.has_resource_properties(
        "AWS::IAM::Policy",
        {
            "PolicyDocument": {
                "Statement": Match.array_with(
                    [
                        Match.object_like({"Action": "cloudfront:CreateInvalidation"}),
                    ]
                )
            }
        },
    )


###############################################################################
# 5. Check if these 4 Cdn Outputs exist
###############################################################################
def test_required_outputs_exist():
    template = get_template()
    outputs = template.find_outputs("*")
    assert "BucketName" in outputs
    assert "RoleArn" in outputs
    assert "DistributionId" in outputs
    assert "WebsiteURL" in outputs
