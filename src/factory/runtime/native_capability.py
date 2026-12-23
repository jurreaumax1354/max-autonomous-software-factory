"""Pinned MAX-native compatibility discovery; no plug-in execution."""
from factory.quality.universal import NATIVE, register_adapter
from factory.runtime.product_intake import _digest


def discover_native(descriptor, pin, target, operation):
    """Match an owner descriptor to one planned operation, never confer authority."""
    keys = {"contract", "name", "version", "destinations", "capabilities"}
    if (not isinstance(descriptor, dict) or descriptor.keys() != keys
            or descriptor["contract"] != "native-capability/v1"
            or not isinstance(descriptor["version"], str)
            or operation not in ("manufacture", "runtime", "export")
            or _digest(descriptor) != pin):
        raise ValueError("invalid native descriptor or pin")
    for key in ("destinations", "capabilities"):
        fields = descriptor[key]
        if not isinstance(fields, list) or not all(isinstance(x, str) for x in fields):
            raise ValueError("invalid descriptor list")
    registry = {}
    name, version = descriptor["name"], descriptor["version"]
    register_adapter(registry, name, version, descriptor["destinations"], descriptor["capabilities"])
    entry = registry[name, version]
    return {"technology": name, "version": version, "pin": pin, "target": target,
            "operation": operation, "maturity": entry["maturity"], "executable": False,
            "matches": target in entry["destinations"] and operation in entry["capabilities"]}


def inventory(target, descriptors=()):
    """Each descriptor is paired with an independently supplied digest."""
    results = {name: [] for name in NATIVE}
    seen = set()
    for descriptor, pin in descriptors:
        for operation in ("manufacture", "runtime", "export"):
            row = discover_native(descriptor, pin, target, operation)
            key = row["technology"], row["version"], operation
            if key in seen:
                raise ValueError("duplicate native capability")
            seen.add(key)
            results[row["technology"]].append(row)
    return results
