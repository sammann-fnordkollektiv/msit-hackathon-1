#!/usr/bin/env python3
import os

import aws_cdk as cdk
from infrastructure.infrastructure_stack import StaticSiteStack

app = cdk.App()
StaticSiteStack(
    app,
    "StaticSiteStack",
    github_repo="sammann-fnordkollektiv/msit-hackathon-1",
)

app.synth()
