#!/bin/bash

cd /volume1/projects/consulttrack

nohup ./venv/bin/python run.py > consulttrack.log 2>&1 &