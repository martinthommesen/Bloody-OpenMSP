"""Model stored-load working space from published anchors and explicit assumptions.

This is a planning worksheet for issue #654. It does not install a fixture,
open a store or authorize dedicated capacity. Small and pilot live bytes match
the measured encrypted v25 seed sizes published in docs/verification/stored-load.md.
"""
import argparse
from fractions import Fraction
import json
import math
import sys

KIB = 1024
MIB = 1024 * 1024
GIB = 1024 * 1024 * 1024
TIB = 1024 ** 4

FIXTURE_VERSION = "openmsp/stored-load/fixture-1"
MODEL_VERSION = "openmsp/stored-load/sizing-1"

# Measured encrypted v25 seed sizes for the two qualified stored fixtures.
# Sources: docs/verification/stored-load.md, observations on 1 January 2027.
MEASURED_SEEDS = {
    "pilot": (5, 2408448),
    "small": (30, 14204928),
}

RECORD_BYTES = 2048
LINK_BYTES = 256
RECORDS_PER_SITE = 100  # 20 assets + 80 configuration items
V25_PARTITION_LIMIT = 64 * MIB

TIERS = {
    "pilot": {"companies": 5, "sites_per_company": 1, "links_per_site": 200, "stored": True},
    "small": {"companies": 1, "sites_per_company": 30, "links_per_site": 200, "stored": True},
    "medium": {"companies": 30, "sites_per_company": 100, "links_per_site": 300, "stored": False},
    "reference": {
        "companies": 300, "sites_per_company": 300, "links_per_site": 300, "stored": False,
        "prior_modeled_working_space_tib": "1.23",
    },
    "stress": {
        "companies": 1000, "sites_per_company": 500, "links_per_site": 600, "stored": False,
        "prior_modeled_working_space_tib": "11.45",
    },
}

DEFAULT_FACTORS = {
    "index_factor": Fraction(1, 2),
    "log_factor": Fraction(2),
    "replicas": Fraction(1),
    "backup_copies": Fraction(1),
    "temp_copies": Fraction(2),
    "reserve_factor": Fraction(1, 5),
}


def ceil_fraction(value):
    return int(-(-value.numerator // value.denominator))


def parse_factor(text):
    try:
        value = Fraction(text)
    except (ValueError, ZeroDivisionError):
        raise ValueError("expected a non-negative decimal or fraction")
    if value < 0:
        raise ValueError("factor must not be negative")
    return value


def anchors():
    pilot_sites, pilot_bytes = MEASURED_SEEDS["pilot"]
    small_sites, small_bytes = MEASURED_SEEDS["small"]
    slope = Fraction(small_bytes - pilot_bytes, small_sites - pilot_sites)
    base = Fraction(pilot_bytes) - slope * pilot_sites
    baseline_serialized = RECORDS_PER_SITE * RECORD_BYTES + 200 * LINK_BYTES
    expansion = slope / baseline_serialized
    return {
        "pilot": {"sites": pilot_sites, "bytes": pilot_bytes},
        "small": {"sites": small_sites, "bytes": small_bytes},
        "fixed_base_bytes": ceil_fraction(base),
        "stored_bytes_per_serialized_site": {
            "pilot_small_links_200": str(slope),
            "expansion_factor": str(expansion),
        },
        "serialized_record_bytes": RECORD_BYTES,
        "serialized_link_bytes": LINK_BYTES,
    }


def census(name):
    spec = TIERS[name]
    sites = spec["companies"] * spec["sites_per_company"]
    assets = sites * 20
    nodes = sites * 80
    links = sites * spec["links_per_site"]
    return {
        "companies": spec["companies"],
        "sites_per_company": spec["sites_per_company"],
        "sites": sites,
        "assets": assets,
        "nodes": nodes,
        "links": links,
        "records": assets + nodes,
        "links_per_site": spec["links_per_site"],
    }


def live_model(name):
    pilot_sites, pilot_bytes = MEASURED_SEEDS["pilot"]
    small_sites, small_bytes = MEASURED_SEEDS["small"]
    slope = Fraction(small_bytes - pilot_bytes, small_sites - pilot_sites)
    base = Fraction(pilot_bytes) - slope * pilot_sites
    spec = TIERS[name]
    shape = census(name)
    serialized_per_site = RECORDS_PER_SITE * RECORD_BYTES + spec["links_per_site"] * LINK_BYTES
    expansion = slope / (RECORDS_PER_SITE * RECORD_BYTES + 200 * LINK_BYTES)
    stored_per_site = serialized_per_site * expansion
    live = ceil_fraction(base + shape["sites"] * stored_per_site)
    per_company = ceil_fraction(base + spec["sites_per_company"] * stored_per_site)
    raw_company = spec["sites_per_company"] * serialized_per_site
    return {
        "live_bytes": live,
        "stored_bytes_per_site": ceil_fraction(stored_per_site),
        "serialized_bytes_per_site": serialized_per_site,
        "serialized_bytes_per_company": raw_company,
        "per_company_envelope_bytes": per_company,
        "v25_partition_limit_bytes": V25_PARTITION_LIMIT,
        "v25_envelope_fits": per_company <= V25_PARTITION_LIMIT,
    }


def model(factors=None, tiers=None):
    chosen = dict(DEFAULT_FACTORS)
    if factors:
        chosen.update(factors)
    for key, value in chosen.items():
        if value < 0:
            raise ValueError("factor %s must not be negative" % key)
    out = {
        "model": MODEL_VERSION,
        "fixture": FIXTURE_VERSION,
        "measured": False,
        "authorization": "modeled estimates only; dedicated capacity and funding require prior authorization",
        "anchors": anchors(),
        "assumptions": {
            "index_factor": str(chosen["index_factor"]),
            "log_factor": str(chosen["log_factor"]),
            "replicas": str(chosen["replicas"]),
            "backup_copies": str(chosen["backup_copies"]),
            "temp_copies": str(chosen["temp_copies"]),
            "reserve_factor": str(chosen["reserve_factor"]),
            "components": (
                "working space = live + indexes + logs + replicas + backup + temporary copies + reserve; "
                "replicas, backup and temporary copies are additional copies beyond live"
            ),
        },
        "tiers": {},
    }
    names = list(TIERS) if tiers is None else tiers
    for name in names:
        if name not in TIERS:
            raise ValueError("unknown tier %s" % name)
        shape = census(name)
        live = live_model(name)
        live_f = Fraction(live["live_bytes"])
        index = ceil_fraction(live_f * chosen["index_factor"])
        logs = ceil_fraction(live_f * chosen["log_factor"])
        replicas = ceil_fraction(live_f * chosen["replicas"])
        backup = ceil_fraction(live_f * chosen["backup_copies"])
        temporary = ceil_fraction(live_f * chosen["temp_copies"])
        subtotal = live["live_bytes"] + index + logs + replicas + backup + temporary
        reserve = ceil_fraction(Fraction(subtotal) * chosen["reserve_factor"])
        total = subtotal + reserve
        row = {
            "tier": name,
            "fixture": FIXTURE_VERSION,
            "companies": shape["companies"],
            "sites_per_company": shape["sites_per_company"],
            "sites": shape["sites"],
            "assets": shape["assets"],
            "nodes": shape["nodes"],
            "links": shape["links"],
            "records": shape["records"],
            "links_per_site": shape["links_per_site"],
            "stored_v25_qualified": TIERS[name]["stored"],
            "measured_anchor": name in MEASURED_SEEDS,
            "live_bytes": live["live_bytes"],
            "index_bytes": index,
            "log_bytes": logs,
            "replica_bytes": replicas,
            "backup_bytes": backup,
            "temporary_bytes": temporary,
            "reserve_bytes": reserve,
            "working_space_bytes": total,
            "working_space_tib": round(total / TIB, 6),
            "serialized_bytes_per_site": live["serialized_bytes_per_site"],
            "stored_bytes_per_site": live["stored_bytes_per_site"],
            "serialized_bytes_per_company": live["serialized_bytes_per_company"],
            "per_company_envelope_bytes": live["per_company_envelope_bytes"],
            "v25_partition_limit_bytes": live["v25_partition_limit_bytes"],
            "v25_envelope_fits": live["v25_envelope_fits"],
        }
        prior = TIERS[name].get("prior_modeled_working_space_tib")
        row["prior_modeled_working_space_tib"] = prior
        out["tiers"][name] = row
    return out


def table(report):
    lines = [
        "tier companies sites assets nodes links records live_GiB working_TiB prior_TiB v25_fits",
    ]
    for name in ("pilot", "small", "medium", "reference", "stress"):
        row = report["tiers"][name]
        prior = row["prior_modeled_working_space_tib"] or "-"
        lines.append(
            "%s %d %d %d %d %d %d %.3f %.3f %s %s"
            % (
                name, row["companies"], row["sites"], row["assets"], row["nodes"],
                row["links"], row["records"], row["live_bytes"] / GIB,
                row["working_space_bytes"] / TIB, prior,
                "yes" if row["v25_envelope_fits"] else "no",
            )
        )
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--format", choices=("json", "table"), default="json")
    parser.add_argument("--index-factor", default=str(DEFAULT_FACTORS["index_factor"]))
    parser.add_argument("--log-factor", default=str(DEFAULT_FACTORS["log_factor"]))
    parser.add_argument("--replicas", default=str(DEFAULT_FACTORS["replicas"]))
    parser.add_argument("--backup-copies", default=str(DEFAULT_FACTORS["backup_copies"]))
    parser.add_argument("--temp-copies", default=str(DEFAULT_FACTORS["temp_copies"]))
    parser.add_argument("--reserve-factor", default=str(DEFAULT_FACTORS["reserve_factor"]))
    args = parser.parse_args(argv)
    try:
        factors = {
            "index_factor": parse_factor(args.index_factor),
            "log_factor": parse_factor(args.log_factor),
            "replicas": parse_factor(args.replicas),
            "backup_copies": parse_factor(args.backup_copies),
            "temp_copies": parse_factor(args.temp_copies),
            "reserve_factor": parse_factor(args.reserve_factor),
        }
    except ValueError as error:
        parser.error(str(error))
    report = model(factors)
    if args.format == "json":
        json.dump(report, sys.stdout, indent=2, sort_keys=True)
        sys.stdout.write("\n")
    else:
        sys.stdout.write(table(report) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
