"""
Pytest configuration and shared fixtures.
"""

import pytest
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


@pytest.fixture
def sample_text_content():
    """Sample educational text for testing."""
    return """Chapter 3: Cellular Respiration

Cellular respiration is the process by which cells break down glucose to produce ATP (adenosine triphosphate), the energy currency of the cell. This process occurs in three main stages: glycolysis, the citric acid cycle (Krebs cycle), and oxidative phosphorylation.

Glycolysis
Glycolysis takes place in the cytoplasm and does not require oxygen. One molecule of glucose (6 carbons) is split into two molecules of pyruvate (3 carbons each). During this process, a net gain of 2 ATP and 2 NADH are produced.

The Citric Acid Cycle
Pyruvate enters the mitochondrial matrix where it is converted to acetyl-CoA, releasing one CO2 and producing one NADH per pyruvate. The acetyl-CoA then enters the citric acid cycle. For each glucose molecule, the cycle turns twice. Each turn produces: 3 NADH, 1 FADH2, 1 ATP (via GTP), and 2 CO2.

Oxidative Phosphorylation
This stage occurs in the inner mitochondrial membrane. Electrons from NADH and FADH2 pass through the electron transport chain. Oxygen serves as the final electron acceptor, forming water.

Total ATP Yield
Per glucose: Theoretical maximum: ~30-32 ATP per glucose in eukaryotes."""