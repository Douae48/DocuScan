"""Contrôle du format, des couleurs et de la résolution des exports."""

from io import BytesIO

import numpy as np
import pytest
from PIL import Image

from src.export import export


@pytest.mark.parametrize("fmt", ["PNG", "JPEG", "PDF"])
@pytest.mark.parametrize("color", [True, False])
def test_export_format_and_dimensions(fmt, color):
    scan = np.full((25, 40), 120, np.uint8)
    if color:
        scan = np.full((25, 40, 3), (20, 80, 180), np.uint8)
    content = export(scan, fmt)
    if fmt == "PDF":
        assert content.startswith(b"%PDF-")
        assert content.rstrip().endswith(b"%%EOF")
        assert b"/Width 40" in content and b"/Height 25" in content
    else:
        with Image.open(BytesIO(content)) as result:
            assert result.format == fmt and result.size == (40, 25)
            expected = [180, 80, 20] if color else [120] * 3
            np.testing.assert_allclose(result.convert("RGB").getpixel((0, 0)), expected, atol=2)
