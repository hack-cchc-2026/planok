#!/bin/bash
set -e

awslocal s3 mb "s3://${STORAGE_BUCKET}" || true
