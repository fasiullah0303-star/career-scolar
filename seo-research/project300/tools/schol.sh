#!/bin/bash
# usage: schol.sh URL [maxlines]  -> compact view of an official scholarship page
python3 "$(dirname "$0")/fetch.py" --max 200000 --grep "deadline|clos|apply|applic|eligib|£|€|\\$|AUD|CAD|NZ|value|worth|award|amount|fee|nationalit|countr|domicil|pakistan|IELTS|criteria|automatic|fund|cover|offer|intake|start|select|notif|assess|require" --ctx 0 "$1" 2>&1 | awk 'length>35' | head -${2:-40} | cut -c1-420
