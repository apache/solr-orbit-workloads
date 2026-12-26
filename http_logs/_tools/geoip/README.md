# GeoIP for the `http_logs` ingest pipeline

OSB's pipeline `http-log-geoip-pipeline` runs OpenSearch's `geoip` processor on `clientip` and keeps the properties `city_name`, `country_name` and `location`. Solr 10.1.0 has no update processor that looks an address up in a GeoIP database (a search of the 10.1.0 and `main` trees for `geoip`, `maxmind` and `geolite` finds nothing), so the converted workload carries it as a class of its own. `ingest_pipeline: geoip` of `append-index-only-with-ingest-pipeline` works on a node that has the class and a database, and fails on any other. This folder holds the source of the class, how to build and install it, and what was measured with it.

## What the OpenSearch processor does (read from `modules/ingest-geoip`, `GeoIpProcessor.java`, 3.10.0)

* It reads the address in `clientip`, looks it up in `GeoLite2-City.mmdb` and writes an object `geoip` with the three properties.
* A property the database does not have is left out; an address with no entry in the database adds no `geoip` object at all.
* `location` is `{lat, lon}`.

The schema of the workload has the Solr counterparts: `geoip_country_name` and `geoip_city_name` (strings) and `geoip_location` (`location_rpt`, written as `"lat,lon"`).

## What `GeoIpUpdateProcessorFactory.java` does

An update processor of about 70 lines (our code, Apache-2.0). Parameters of the chain entry: `database` (required, the path of the database file on the node), `fieldName` (default `clientip`), `countryField`, `cityField`, `locationField` (defaults `geoip_country_name`, `geoip_city_name`, `geoip_location`). For each document it looks the address up with MaxMind's `DatabaseReader` and sets the three fields, each only when the database has the value. The value must be an IPv4 or IPv6 literal: anything else (a host name included) fails the document with a 400 before anything is looked up, so a value in a document never makes the node resolve a name through DNS; OpenSearch's pipeline also fails the document for a value that is not an address.

## What you need

1. **A JDK 21 or later** to compile the class.
2. **Three jars of the node's own Solr 10.1.0** to compile against: `solr-core-10.1.0.jar`, `solr-solrj-10.1.0.jar` and `lucene-core-10.4.0.jar`, which the Solr distribution holds in `server/solr-webapp/webapp/WEB-INF/lib/`.
3. **MaxMind's reader and what it needs at run time**, from Maven Central, all Apache-2.0: `com.maxmind.geoip2:geoip2:4.4.0`, `com.maxmind.db:maxmind-db:3.2.0` and `com.fasterxml.jackson.datatype:jackson-datatype-jsr310:2.22.4` (the other Jackson jars the reader needs are Solr's own). These are the versions OpenSearch 3.10.0's module ships; the compile needs the first two only.
4. **A GeoLite2 City database** (`GeoLite2-City.mmdb`), described in the next section.

## The database

The file is MaxMind's data, not part of this workload, and not under the licence of this workload.

* **From MaxMind** ([GeoLite free geolocation data](https://dev.maxmind.com/geoip/geolite2-free-geolocation-data/)): a MaxMind account is required, and a licence key generated in it authenticates the download. GeoLite City comes as a binary `.mmdb` file or as `.csv`; the `.mmdb` is the one the reader takes. The page says the GeoLite End User License Agreement requires users to keep the data up to date (delete a database within 30 days of a new release) and limits downloads to 30 a day, and that GeoLite is less accurate than MaxMind's paid GeoIP data and not recommended for commercial use. The terms themselves are in the EULA that page links to; read them before you use or keep a copy.
* **A mirror**, [`wp-statistics/GeoLite2-City`](https://github.com/wp-statistics/GeoLite2-City): a public repository of the WP Statistics team (not MaxMind's) that holds `GeoLite2-City.mmdb.gz`, refreshed by a scheduled job on Tuesdays and Fridays and served through the jsDelivr CDN and npm (`geolite2-city`). Its page says the data is governed by MaxMind's GeoLite EULA and states CC BY-SA 4.0. It is gzip-compressed, so unpack it to get the `.mmdb`. Whether a public copy meets MaxMind's EULA was not checked here, so it is a convenience for a trial, and MaxMind is the source whose terms you accept.
* The measurements below used the file in the OpenSearch 3.10.0 image (built 2019-11-12). A newer file has other entries and other coordinates, so the counts below hold for that file only; a run on another file should be compared with OpenSearch's pipeline on the same file.

## Build

```sh
javac --release 21 \
  -cp solr-core-10.1.0.jar:solr-solrj-10.1.0.jar:lucene-core-10.4.0.jar:geoip2-4.4.0.jar:maxmind-db-3.2.0.jar \
  -d out GeoIpUpdateProcessorFactory.java
jar cf solr-orbit-geoip.jar -C out .
```

## Put it on the node

`<lib/>` in `solrconfig.xml` is ignored in Solr 10.1.0, so the jars have to be on the node when it starts, as a module: a directory `modules/geoip/lib` of the Solr installation with `solr-orbit-geoip.jar`, `geoip2-4.4.0.jar`, `maxmind-db-3.2.0.jar` and `jackson-datatype-jsr310-2.22.4.jar`, and `SOLR_MODULES=geoip` in the environment of the node (the node log then says *Added module geoip … with 4 libs*). With the Docker image:

```sh
docker run -d --name solr -p 8983:8983 -e SOLR_MODULES=geoip \
  -v "$PWD/lib:/opt/solr/modules/geoip/lib:ro" -v "$PWD/db:/opt/geoip:ro" \
  solr:10.1.0 solr start -c -f
```

Do not mount the jars at `/var/solr/data/lib`: Docker then creates `/var/solr/data` owned by root and the embedded ZooKeeper cannot create its data directory (the node does not start).

## The chain, the operation and the database path

Already in the workload: the chain `http-log-geoip-pipeline` and the handler `/update/http-log-geoip-pipeline` in the config sets `configsets/logs-<n>_geoip` (a copy of each `logs-<n>` with the chain added: a chain that names the class does not load on a node without it, and then the collection cannot be created, so the other procedures use config sets without it), the operation `index-append-with-ingest-geoip-pipeline` in `operations/default.json`, and the choice `ingest_pipeline: geoip` of the procedure `append-index-only-with-ingest-pipeline`, which creates the collections from the `_geoip` config sets. The chain names the database as `${geoip.database:/opt/geoip/GeoLite2-City.mmdb}`: mount the file at that path, or start the node with `-Dgeoip.database=<path>` (`SOLR_OPTS`).

On a node that does not have the class, `ingest_pipeline: geoip` stops at the creation of the first collection with *Underlying core creation failed* (HTTP 400); `baseline` and `grok`, and every other procedure, are not affected (measured on a Solr 10.1.0 node without the module).

The config sets of this variant keep the name `logs-<n>_geoip` whatever `collection_prefix` is. The procedure deletes them with its collections; if a run died between the upload and the end, delete them (and the collections that use them) by hand before the next run, since the node keeps a config set under its name.

## What was measured

Solr 10.1.0 against OpenSearch 3.10.0, the same database file, the `clientip` of the first 1,000 documents of `documents-181998` (140 distinct addresses):

* OpenSearch's pipeline (`_simulate`) gives a `geoip` object for 942 of the 1,000 lines and none for the other 58.
* The Solr chain gives the three fields for the same 942 lines and none for the same 58. Country and city are equal on every line and the coordinates are equal to four decimals: **0 of 1,000 lines differ**.
* Examples: `40.135.0.0` United States / Lincoln / 40.7597,-96.6542; `26.1.0.0` United States, no city; `2.1.0.0` France / Cheix-en-Retz.

Not measured: the whole corpus through the chain, and the indexing rate of the chain against OpenSearch's. The addresses of the corpus are synthetic (`0.x.y.z`, `40.135.0.0`, …), so the share with an entry (94 %) says nothing about real traffic.
