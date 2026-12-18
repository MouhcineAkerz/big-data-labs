#!/usr/bin/env bash
# Envoie les données dans HDFS et lance les 3 jobs sur le cluster Docker.
# Prérequis : docker compose up -d (dans ce dossier), cluster démarré.
set -euo pipefail
cd "$(dirname "$0")"
STREAMING=/opt/hadoop-3.2.1/share/hadoop/tools/lib/hadoop-streaming-3.2.1.jar
DIR=/mon_premier_tp

docker exec namenode bash -c "apt-get -qq update >/dev/null 2>&1 || true; which python3 >/dev/null || apt-get -qq install -y python3 >/dev/null"
docker exec nodemanager bash -c "which python3 >/dev/null || (apt-get -qq update && apt-get -qq install -y python3) >/dev/null"
docker cp data/purchases.txt namenode:/tmp/purchases.txt
docker cp mapreduce/. namenode:/tmp/mapreduce/
docker exec namenode hdfs dfs -mkdir -p $DIR
docker exec namenode hdfs dfs -put -f /tmp/purchases.txt $DIR/

job() { # sortie mapper reducer
  docker exec namenode hdfs dfs -rm -r -f $DIR/$1 >/dev/null
  docker exec namenode hadoop jar $STREAMING \
    -files /tmp/mapreduce/$2,/tmp/mapreduce/$3 \
    -mapper "python3 $2" -reducer "python3 $3" \
    -input $DIR/purchases.txt -output $DIR/$1
  docker exec namenode hdfs dfs -cat $DIR/$1/part-00000
}

job joboutput            mapper.py          reducer.py
job joboutput_categories mapper_category.py reducer.py
job joboutput_max        mapper.py          reducer_max.py
docker exec namenode hdfs dfs -ls $DIR
