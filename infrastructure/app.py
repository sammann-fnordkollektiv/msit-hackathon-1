#!/usr/bin/env python3

import aws_cdk as cdk
from infrastructure.infrastructure_stack import StaticSiteStack

app = cdk.App()

StaticSiteStack(
    app,
    "StaticSiteStack",
    github_repo="sammann-fnordkollektiv@8333551/msit-hackathon-1@1489607541",
)

app.synth()
