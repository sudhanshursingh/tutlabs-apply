from setuptools import setup

setup(
    name="jobpilot",
    version="0.1.0",
    package_dir={
        "jobpilot_core": "packages/core/src/jobpilot_core",
        "jobpilot_matching": "packages/matching/src/jobpilot_matching",
        "jobpilot_validation": "packages/validation/src/jobpilot_validation",
        "jobpilot_resume": "packages/resume/src/jobpilot_resume",
        "jobpilot_applications": "packages/applications/src/jobpilot_applications",
        "jobpilot_sources": "packages/sources/src/jobpilot_sources",
        "jobpilot_security": "packages/security/src/jobpilot_security",
        "jobpilot_notifications": "packages/notifications/src/jobpilot_notifications",
        "jobpilot_api": "apps/api/src/jobpilot_api",
        "jobpilot_worker": "apps/worker/src/jobpilot_worker",
    },
    packages=[
        "jobpilot_core",
        "jobpilot_matching",
        "jobpilot_validation",
        "jobpilot_resume",
        "jobpilot_applications",
        "jobpilot_sources",
        "jobpilot_security",
        "jobpilot_notifications",
        "jobpilot_api",
        "jobpilot_worker",
    ],
)
