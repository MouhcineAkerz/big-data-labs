# Big Data Labs

Two coursework labs from CMC Casablanca-Settat: Hadoop MapReduce jobs written in Python, and a three-node Cassandra cluster in Docker.

## Hadoop MapReduce

Three jobs read a small sales log (50 lines, 37 cities, 17 categories) and calculate total sales per store, total sales per category and the largest sale in each store. I ran them with Hadoop Streaming on HDFS and YARN and kept the [cluster outputs](hadoop/resultats).

```mermaid
flowchart LR
    A[purchases.txt] --> B[Mapper<br/>key and amount]
    B --> C[Shuffle<br/>sorted by key]
    C --> D[Reducer<br/>sum or maximum]
    D --> E[Result per key]
```

The reducer relies on this sort. It handles one key at a time and does not keep the whole file in memory.

![Bar chart of sales by category, with cameras first](docs/ventes-par-categorie.svg)

### Run the jobs without a cluster

You need Python 3.12 and Bash.

```bash
bash hadoop/run_local.sh mapper_category.py reducer.py
```

### Check the results

```bash
pip install pytest
pytest -v
```

The five tests replay the jobs locally and compare them with the outputs saved from the cluster.

### Known issue

The cluster cannot be started from this repository yet, because the file `hadoop/config/hadoop.env` is missing. The local jobs and the five tests work. The automatic check on GitHub fails on this file only.

## Cassandra cluster

Three Cassandra 5.0 nodes, one data centre and three racks.

```bash
cd cassandra
docker compose up -d
docker exec cassandra1 nodetool status
```

Wait until the three nodes show `UN` (up and normal). With a replication factor of three, a `QUORUM` read needs two answers, so it still works when one node is down.

```sql
CREATE KEYSPACE boutique
  WITH replication = {'class': 'NetworkTopologyStrategy', 'dc1': 3};
```

## Limits

- The sales file is very small. These labs show how the jobs work, not how they perform at scale.
- All nodes run on one computer, so a failure of the computer stops the whole cluster.

---

[Mouhcine Akerzoul](https://github.com/MouhcineAkerz), Casablanca
