#!/usr/bin/env python3
"""
assemble_final_chunks.py
Final assembly and integrity verification of the complete three-layer processing chain
"""

import asyncio
import hashlib
import json
import logging
from pathlib import Path
from typing import List, Dict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FinalAssemblyProcessor:
    """
    Assembles all three layers and performs final integrity verification
    """

    def __init__(self, chunk_directory: Path):
        self.chunk_directory = chunk_directory

    async def verify_complete_chain(self) -> bool:
        """Verify integrity of the complete three-layer processing chain"""
        # Load all manifests
        manifests = {}
        for manifest_file in self.chunk_directory.glob("*_manifest.json"):
            with open(manifest_file, 'r', encoding='utf-8') as f:
                manifests[manifest_file.stem] = json.load(f)

        # Verify required stages
        required_stages = ["processing_pipeline", "translation_completed", "optimization_completed"]
        stages_completed = [key for key in required_stages if any(key in manifest.values() for manifest in manifests.values())]

        if len(stages_completed) != len(required_stages):
            logger.error(f"Incomplete processing chain. Completed: {stages_completed}")
            return False

        # Verify original SHA consistency across all layers
        original_shas = set()
        for manifest in manifests.values():
            if "original_sha256" in manifest:
                original_shas.add(manifest["original_sha256"])

        if len(original_shas) != 1:
            logger.error(f"Inconsistent SHA values across processing layers: {original_shas}")
            return False

        logger.info(f"Complete processing chain verified. Original SHA: {list(original_shas)[0]}")
        return True

    async def generate_final_report(self) -> Dict:
        """Generate comprehensive final processing report"""
        report = {
            "assembly_timestamp": __import__('time').time(),
            "integrity_verified": await self.verify_complete_chain(),
            "processing_statistics": {},
            "recommendations": [],
            "next_steps": ["hypothesis_validation", "experimental_design", "workflow_generation"]
        }

        # Collect statistics from all manifests
        for manifest_file in self.chunk_directory.glob("*_manifest.json"):
            with open(manifest_file, 'r', encoding='utf-8') as f:
                manifest = json.load(f)
                report["processing_statistics"][manifest_file.stem] = manifest

        # Generate recommendations based on quality scores
        optimization_manifest = None
        for manifest_file in self.chunk_directory.glob("*optimization_layer_manifest.json"):
            with open(manifest_file, 'r', encoding='utf-8') as f:
                optimization_manifest = json.load(f)
                break

        if optimization_manifest and optimization_manifest.get("final_quality_score", 0) < 0.8:
            report["recommendations"].append("Quality score below threshold - consider manual review")
        elif optimization_manifest:
            report["recommendations"].append("Ready for hypothesis validation phase")

        return report

async def main():
    import argparse

    parser = argparse.ArgumentParser(description="Final Assembly and Verification")
    parser.add_argument("--chunk-dir", required=True, help="Directory containing all processed chunks")

    args = parser.parse_args()

    processor = FinalAssemblyProcessor(Path(args.chunk_dir))

    try:
        # Verify complete chain
        integrity_ok = await processor.verify_complete_chain()

        # Generate final report
        report = await processor.generate_final_report()

        # Save final report
        report_path = Path(args.chunk_dir) / "final_assembly_report.json"
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2)

        logger.info(f"Final assembly completed. Report: {report_path}")
        logger.info(f"Integrity verification: {'PASSED' if integrity_ok else 'FAILED'}")

    except Exception as e:
        logger.error(f"Final assembly failed: {str(e)}")
        raise

if __name__ == "__main__":
    asyncio.run(main())
