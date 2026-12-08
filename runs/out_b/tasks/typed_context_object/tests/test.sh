#!/bin/bash
# Verifier. Copies the feature tests into the repo, runs the whole suite and writes the reward.
mkdir -p /logs/verifier
cd /app
cp /tests/test_feature_*.py tests/
python -S /tests/run_tests.py
