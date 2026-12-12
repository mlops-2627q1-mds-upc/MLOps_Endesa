"""Create an explicit deployment config from verified local checkpoint/params bytes."""

import argparse
import json
from pathlib import Path
import sys

from src.deployment.config import (
    PROVENANCE,
    DeploymentConfig,
    checkpoint_files,
    file_sha256,
    fingerprint,
    write_new,
)
from src.deployment.release import verify_release


def main(argv=None):
    """Select without provisioning services, copying weights or overwriting evidence."""
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("deployment-id", "target-hostname", "source-commit", "image-id", "docker-socket"):
        parser.add_argument("--" + name, required=True)
    for name in ("checkpoint", "from-checkpoint", "params", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("cpu-threads", "memory-mb", "port"):
        parser.add_argument("--" + name, type=int, required=True)
    parser.add_argument("--release-manifest", type=Path)
    parser.add_argument("--validation-dir", type=Path)
    parser.add_argument("--image-reference")
    args = parser.parse_args(argv)
    try:
        release = None
        if any((args.release_manifest, args.validation_dir, args.image_reference)):
            if not all((args.release_manifest, args.validation_dir, args.image_reference)):
                raise ValueError(
                    "Supply release-manifest, validation-dir and image-reference together"
                )
            release = {
                "manifest": str(args.release_manifest),
                "manifest_sha256": file_sha256(args.release_manifest),
                "validation_dir": str(args.validation_dir),
                "image_reference": args.image_reference,
            }
        selected = json.loads(PROVENANCE.read_text(encoding="utf-8"))
        manifest = checkpoint_files(args.from_checkpoint)
        config = DeploymentConfig(
            schema_version=2 if release is not None else 1,
            release=release,
            deployment_id=args.deployment_id,
            target_hostname=args.target_hostname,
            source_commit=args.source_commit,
            image_id=args.image_id,
            docker_socket=args.docker_socket,
            checkpoint=str(args.checkpoint),
            checkpoint_tree_sha256=fingerprint(manifest),
            checkpoint_sha256=selected["model_safetensors_sha256"],
            training_run_id=selected["training_run_id"],
            params=str(args.params),
            params_sha256=file_sha256(args.params),
            cpu_threads=args.cpu_threads,
            memory_mb=args.memory_mb,
            port=args.port,
        )
        config.validate()
        binding = verify_release(config)
        config.verify_artifacts(args.from_checkpoint, release=binding)
        write_new(args.output, config.as_dict())
        print(json.dumps({"config_sha256": config.config_sha256, "output": str(args.output)}))
        return 0
    except (OSError, ValueError, KeyError) as error:
        print(f"Config selection failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
