<p align="center"><img src="docs/banniere.svg" alt="Big Data Labs : Hadoop MapReduce en Python et cluster Cassandra 3 nœuds" width="100%"></p>

<p align="center">
  <a href="https://github.com/MouhcineAkerz/big-data-labs/actions/workflows/tests.yml"><img alt="tests" src="https://github.com/MouhcineAkerz/big-data-labs/actions/workflows/tests.yml/badge.svg"></a>
  <img alt="Hadoop" src="https://img.shields.io/badge/Hadoop-3.2.1-66CCFF?logo=apachehadoop&logoColor=black">
  <img alt="Cassandra" src="https://img.shields.io/badge/Cassandra-5.0-1287B1?logo=apachecassandra&logoColor=white">
  <img alt="Python" src="https://img.shields.io/badge/Python-MapReduce-3776AB?logo=python&logoColor=white">
  <img alt="Docker" src="https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white">
</p>

Travaux pratiques Big Data réalisés à la CMC Casablanca-Settat, rendus reproductibles : chaque cluster se lance avec Docker Compose, et chaque job MapReduce est vérifié par des tests qui rejouent le calcul et le comparent aux sorties obtenues sur le cluster.

| Lab | Contenu | Dossier |
|---|---|---|
| **Hadoop MapReduce** | Cluster HDFS + YARN (4 conteneurs), 6 activités en Python avec Hadoop Streaming | [`hadoop/`](hadoop) |
| **Cluster Cassandra** | 3 nœuds Cassandra 5.0, 1 datacenter, 3 racks, snitch `GossipingPropertyFileSnitch` | [`cassandra/`](cassandra) |

---

## Hadoop MapReduce en Python

Données : un extrait de journal de ventes (`date`, `heure`, `magasin`, `catégorie`, `montant`, `paiement`), séparé par des tabulations.

| # | Activité | Mapper → Reducer | Résultat |
|---|---|---|---|
| 1 | Charger le fichier dans HDFS | `hdfs dfs -put` | [`1_hdfs_ls.txt`](hadoop/resultats/1_hdfs_ls.txt) |
| 2 | Extraire `magasin → montant` | `mapper.py` | [`2_mapper_extrait.txt`](hadoop/resultats/2_mapper_extrait.txt) |
| 3 | Premier reducer (20 lignes) | `mapper.py` → `reducer.py` | [`3_reducer_20_premieres_lignes.txt`](hadoop/resultats/3_reducer_20_premieres_lignes.txt) |
| 4 | Total des ventes par magasin | `mapper.py` → `reducer.py` | [`4_ventes_par_magasin.txt`](hadoop/resultats/4_ventes_par_magasin.txt) |
| 5 | Total des ventes par catégorie | `mapper_category.py` → `reducer.py` | [`5_ventes_par_categorie.txt`](hadoop/resultats/5_ventes_par_categorie.txt) |
| 6 | Plus grosse vente par magasin | `mapper.py` → `reducer_max.py` | [`6_vente_max_par_magasin.txt`](hadoop/resultats/6_vente_max_par_magasin.txt) |

<p align="center"><img src="docs/ventes-par-categorie.svg" alt="Diagramme en barres des ventes par catégorie : appareils photo en tête avec 1 613,35 dollars" width="85%"></p>

### Comment marche un job

```mermaid
flowchart LR
    A[purchases.txt<br/>dans HDFS] --> M1[map] & M2[map]
    M1 & M2 -- "clé \t valeur" --> S[shuffle + tri<br/>par clé]
    S --> R[reduce<br/>somme ou max]
    R --> O[part-00000]
```

Le mapper émet `clé\tmontant`. Hadoop trie par clé, donc le reducer voit toutes les lignes d'une même clé à la suite : il cumule tant que la clé ne change pas, puis écrit le total (ou le maximum).

### Lancer

```bash
cd hadoop
docker compose up -d          # namenode, datanode, resourcemanager, nodemanager
bash run_hadoop.sh            # met les données dans HDFS et lance les 3 jobs
```

Interfaces : HDFS sur http://localhost:9870, YARN sur http://localhost:8088.

Sans cluster, le même calcul tourne en local, `sort` jouant le rôle du shuffle :

```bash
bash hadoop/run_local.sh mapper_category.py reducer.py
pytest -v                     # rejoue les 5 jobs et compare aux sorties du cluster
```

---

## Cluster Cassandra 3 nœuds

```bash
cd cassandra
docker compose up -d
docker exec cassandra1 nodetool status      # attendre 3 lignes « UN » (Up / Normal)
docker exec -it cassandra1 cqlsh
```

| Nœud | Rack | Port CQL sur l'hôte |
|---|---|---|
| `cassandra1` (seed) | `rack1` | 9142 |
| `cassandra2` | `rack2` | 9143 |
| `cassandra3` | `rack3` | 9144 |

Exemple avec un facteur de réplication de 3 : chaque ligne existe sur les 3 nœuds, et une lecture en `QUORUM` répond même si un nœud tombe.

```sql
CREATE KEYSPACE boutique
  WITH replication = {'class': 'NetworkTopologyStrategy', 'dc1': 3};
USE boutique;
CREATE TABLE ventes (magasin text, jour date, id timeuuid, montant decimal,
                     PRIMARY KEY ((magasin), jour, id));
CONSISTENCY QUORUM;
```

Chaque nœud a un tas Java de 512 Mo, ce qui permet de faire tourner les 3 sur un portable.

---

## Structure

```
big-data-labs/
├── hadoop/
│   ├── docker-compose.yml     cluster HDFS + YARN
│   ├── config/hadoop.env      configuration Hadoop
│   ├── data/purchases.txt     données d'entrée
│   ├── mapreduce/             mappers et reducers Python
│   ├── resultats/             sorties obtenues sur le cluster
│   ├── run_hadoop.sh          jobs sur le cluster
│   └── run_local.sh           même calcul en local
├── cassandra/
│   └── docker-compose.yml     3 nœuds Cassandra
└── tests/                     pytest : local = cluster
```

<p align="center">Réalisé par <a href="https://github.com/MouhcineAkerz">Mouhcine Akerzoul</a> · Casablanca</p>
