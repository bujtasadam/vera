#!/bin/sh
case "$1" in
  *Username*) printf "%s\n" "$GH_USER" ;;
  *) printf "%s\n" "$GH_TOKEN" ;;
esac

