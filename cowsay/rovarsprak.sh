#!/usr/bin/env bash

echo "$*" | sed -E 's/([bcdfghjklmnpqrstvwxzBCDFGHJKLMNPQRSTVWXZ])/\1o\1/g'