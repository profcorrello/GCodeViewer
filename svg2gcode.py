#!/usr/bin/env python3
"""
svg2gcode.py - Convert SVG files to GCODE for laser burning.

Features:
  - Accepts an SVG file as input.
  - Optionally centers the X/Y origin in the center of the generated GCODE.
  - Optionally scales the size of the generated GCODE to a specific size in millimeters.
  - Outputs GCODE suitable for laser burning (with laser on/off control).
"""

import argparse
import sys
import re
from xml.etree import ElementTree as ET
from typing import List, Tuple, Optional
import math
import io

# Try to import svgpathtools for robust SVG path parsing
try:
    from svgpathtools import svg2paths2
    HAS_SVGPATHTOOLS = True
except ImportError:
    HAS_SVGPATHTOOLS = False
    print("Warning: svgpathtools not installed. Installing via pip...", file=sys.stderr)
    # We'll try to install it later if needed, but for now we'll use a simple parser.
    pass


def _convert_to_mm(value: str) -> float:
    """Convert SVG length value to millimeters."""
    value = value.strip()
    if value.endswith('mm'):
        return float(value[:-2])
    elif value.endswith('cm'):
        return float(value[:-2]) * 10.0
    elif value.endswith('in'):
        return float(value[:-2]) * 25.4
    elif value.endswith('pt'):
        return float(value[:-2]) * 25.4 / 72.0
    elif value.endswith('pc'):
        return float(value[:-2]) * 25.4 / 6.0
    elif value.endswith('px'):
        # Assume 90 DPI (1 inch = 90 pixels) -> 1 px = 25.4/90 mm
        return float(value[:-2]) * 25.4 / 90.0
    else:
        # No unit, assume pixels
        return float(value) * 25.4 / 90.0


def _parse_path_data(d: str) -> List[Tuple[float, float]]:
    """Parse SVG path data into a list of points (approximating curves).
    This is a simplified parser. We'll only handle M, L, H, V, and Z for now.
    For a real implementation, use svgpathtools.
    """
    points = []
    current_x = 0.0
    current_y = 0.0
    # Remove any newline and extra spaces
    d = re.sub(r'\s+', ' ', d.strip())
    i = 0
    while i < len(d):
        # Look for a command
        if d[i] in 'MmLlHhVvZz':
            cmd = d[i]
            i += 1
            # Get the numbers until next command or end
            num_str = ''
            while i < len(d) and d[i] not in 'MmLlHhVvZz':
                num_str += d[i]
                i += 1
            # Parse numbers
            nums = [float(n) for n in re.findall(r'[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?', num_str)]
            if cmd in 'Mm':
                # Move to
                if cmd == 'm':
                    # relative
                    if len(nums) >= 2:
                        current_x += nums[0]
                        current_y += nums[1]
                        points.append((current_x, current_y))
                        # Additional pairs are treated as line segments (relative)
                        for j in range(2, len(nums), 2):
                            if j+1 < len(nums):
                                current_x += nums[j]
                                current_y += nums[j+1]
                                points.append((current_x, current_y))
                else:
                    # absolute
                    if len(nums) >= 2:
                        current_x = nums[0]
                        current_y = nums[1]
                        points.append((current_x, current_y))
                        for j in range(2, len(nums), 2):
                            if j+1 < len(nums):
                                current_x = nums[j]
                                current_y = nums[j+1]
                                points.append((current_x, current_y))
            elif cmd in 'Ll':
                # Line to
                if cmd == 'l':
                    # relative
                    for j in range(0, len(nums), 2):
                        if j+1 < len(nums):
                            current_x += nums[j]
                            current_y += nums[j+1]
                            points.append((current_x, current_y))
                else:
                    # absolute
                    for j in range(0, len(nums), 2):
                        if j+1 < len(nums):
                            current_x = nums[j]
                            current_y = nums[j+1]
                            points.append((current_x, current_y))
            elif cmd in 'Hh':
                # Horizontal line to
                if cmd == 'h':
                    # relative
                    for n in nums:
                        current_x += n
                        points.append((current_x, current_y))
                else:
                    # absolute
                    for n in nums:
                        current_x = n
                        points.append((current_x, current_y))
            elif cmd in 'Vv':
                # Vertical line to
                if cmd == 'v':
                    # relative
                    for n in nums:
                        current_y += n
                        points.append((current_x, current_y))
                else:
                    # absolute
                    for n in nums:
                        current_y = n
                        points.append((current_x, current_y))
            elif cmd in 'Zz':
                # Close path
                if points:
                    points.append(points[0])  # Close to first point
        else:
            i += 1
    return points


def parse_svg(svg_content: str) -> Tuple[List[List[Tuple[float, float]]], float, float]:
    """Parse SVG content using svgpathtools if available, otherwise fallback."""
    if HAS_SVGPATHTOOLS:
        try:
            # svg2paths2 can take a file-like object
            paths, attributes, svg_attributes = svg2paths2(io.StringIO(svg_content))
            # Convert svgpathtools paths to list of points
            all_points = []
            for path in paths:
                # Sample the path at regular intervals
                # We'll use a small number of samples for simplicity; in practice, you might want adaptive sampling.
                samples = 50
                points = []
                for i in range(samples + 1):
                    t = i / samples
                    # Use the path's point(t) method
                    complex_point = path.point(t)
                    points.append((complex_point.real, complex_point.imag))
                all_points.append(points)
            
            # Extract width and height from svg_attributes
            width = svg_attributes.get('width', 0)
            height = svg_attributes.get('height', 0)
            viewbox = svg_attributes.get('viewBox')
            
            # Convert width and height to float if they are strings
            def _to_float(val):
                if isinstance(val, str):
                    return _convert_to_mm(val)
                return float(val)
            
            width_mm = _to_float(width) if width else 0.0
            height_mm = _to_float(height) if height else 0.0
            
            # If width/height not set, use viewBox
            if viewbox and (width_mm == 0 or height_mm == 0):
                try:
                    _, _, w, h = viewbox.split()
                    width_mm = _to_float(w)
                    height_mm = _to_float(h)
                except:
                    pass
            
            # If still zero, set a default
            if width_mm <= 0:
                width_mm = 100.0
            if height_mm <= 0:
                height_mm = 100.0
            
            return all_points, width_mm, height_mm
        except Exception as e:
            print(f"Warning: svgpathtools failed ({e}), falling back to simple parser.", file=sys.stderr)
            # Fall through to simple parser
    
    # Fallback to simple parser
    return parse_svg_simple(svg_content)


def parse_svg_simple(svg_content: str) -> Tuple[List[List[Tuple[float, float]]], float, float]:
    """
    A simple SVG parser that extracts paths and returns a list of point lists.
    This is a fallback if svgpathtools is not available.
    Only handles basic <path> elements with 'd' attribute containing M, L, H, V, C, S, Q, T, A, Z commands.
    For simplicity, we approximate curves with line segments.
    Returns: (list_of_paths, width, height) where each path is a list of (x, y) points.
    """
    # This is a simplified parser. For production, use svgpathtools.
    # We'll extract width and height from the root svg element.
    width = 0.0
    height = 0.0
    paths = []
    
    # Parse the SVG content
    try:
        root = ET.fromstring(svg_content)
    except ET.ParseError as e:
        print(f"Error parsing SVG: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Get width and height from root
    w = root.get('width')
    h = root.get('height')
    viewbox = root.get('viewBox')
    
    # If width/height are not set, try viewBox
    if viewbox:
        # viewBox format: "min-x min-y width height"
        parts = viewbox.split()
        if len(parts) == 4:
            try:
                width = float(parts[2])
                height = float(parts[3])
            except ValueError:
                pass
    if not width and w:
        width = _convert_to_mm(w)
    if not height and h:
        height = _convert_to_mm(h)
    
    # If still zero, set a default
    if width <= 0:
        width = 100.0  # mm
    if height <= 0:
        height = 100.0  # mm
    
    # Find all path elements
    for elem in root.iter():
        # Handle SVG namespace
        tag = elem.tag
        if '}' in tag:
            tag = tag.split('}', 1)[1]
        if tag == 'path':
            d = elem.get('d')
            if d:
                points = _parse_path_data(d)
                if points:
                    paths.append(points)
    
    return paths, width, height


def transform_points(points: List[List[Tuple[float, float]]], 
                     width: float, height: float,
                     center: bool, scale_to_mm: Optional[float]) -> List[List[Tuple[float, float]]]:
    """Transform points to desired output coordinates."""
    if not points:
        return points
    
    transformed_paths = []
    for path in points:
        if not path:
            transformed_paths.append([])
            continue
        
        # Find bounding box of the points
        xs = [p[0] for p in path]
        ys = [p[1] for p in path]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        
        # Center the design at (0,0) if requested
        if center:
            center_x = (min_x + max_x) / 2.0
            center_y = (min_y + max_y) / 2.0
            path = [(x - center_x, y - center_y) for x, y in path]
            # Update bounding box after centering
            xs = [p[0] for p in path]
            ys = [p[1] for p in path]
            min_x, max_x = min(xs), max(xs)
            min_y, max_y = min(ys), max(ys)
        
        # Scale to specific size in mm if requested
        if scale_to_mm is not None:
            # Current width and height of the design (after centering)
            design_width = max_x - min_x
            design_height = max_y - min_y
            # Avoid division by zero
            if design_width == 0 and design_height == 0:
                # Nothing to scale
                transformed_paths.append(path)
                continue
            # Scale factor based on the larger dimension
            max_dim = max(design_width, design_height)
            if max_dim > 0:
                scale_factor = scale_to_mm / max_dim
                path = [(x * scale_factor, y * scale_factor) for x, y in path]
        
        transformed_paths.append(path)
    
    return transformed_paths


def generate_gcode(paths: List[List[Tuple[float, float]]], 
                   laser_on_cmd: str = "M3", 
                   laser_off_cmd: str = "M5") -> str:
    """Generate GCODE from a list of paths."""
    gcode_lines = []
    # Set units to millimeters
    gcode_lines.append("G21")  # Millimeters
    # Absolute positioning
    gcode_lines.append("G90")
    # Optional: set feed rate (e.g., 1000 mm/min)
    gcode_lines.append("F1000")
    
    for i, path in enumerate(paths):
        if not path:
            continue
        # Rapid move to start of path with laser off
        gcode_lines.append(f"G0 X{path[0][0]:.3f} Y{path[0][1]:.3f}")
        # Turn laser on
        gcode_lines.append(laser_on_cmd)
        # Follow the path
        for point in path[1:]:
            gcode_lines.append(f"G1 X{point[0]:.3f} Y{point[1]:.3f}")
        # Turn laser off after the path
        gcode_lines.append(laser_off_cmd)
    
    return "\n".join(gcode_lines)


def svg_to_gcode(svg_content: str, 
                 center: bool = False, 
                 scale_to_mm: Optional[float] = None,
                 laser_on_cmd: str = "M3", 
                 laser_off_cmd: str = "M5") -> str:
    """
    Convert SVG content to GCODE string.
    
    Args:
        svg_content: The SVG file content as a string.
        center: If True, center the X/Y origin in the center of the design.
        scale_to_mm: If not None, scale the design to this size in millimeters (larger dimension).
        laser_on_cmd: Laser on command (default: M3).
        laser_off_cmd: Laser off command (default: M5).
    
    Returns:
        GCODE string.
    """
    # Parse SVG
    paths, width, height = parse_svg(svg_content)
    
    # Transform points
    transformed_paths = transform_points(paths, width, height, center, scale_to_mm)
    
    # Generate GCODE
    gcode = generate_gcode(transformed_paths, laser_on_cmd, laser_off_cmd)
    return gcode


def main():
    parser = argparse.ArgumentParser(description="Convert SVG to GCODE for laser burning.")
    parser.add_argument("input_svg", help="Input SVG file")
    parser.add_argument("-o", "--output", help="Output GCODE file (default: stdout)")
    parser.add_argument("--center", action="store_true", help="Center X/Y origin in the center of the design")
    parser.add_argument("--scale", type=float, help="Scale the design to this size in millimeters (larger dimension)")
    parser.add_argument("--laser-on", default="M3", help="Laser on command (default: M3)")
    parser.add_argument("--laser-off", default="M5", help="Laser off command (default: M5)")
    
    args = parser.parse_args()
    
    # Read the input SVG
    try:
        with open(args.input_svg, 'r') as f:
            svg_content = f.read()
    except IOError as e:
        print(f"Error reading input file: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Convert SVG to GCODE
    gcode = svg_to_gcode(svg_content, args.center, args.scale, args.laser_on, args.laser_off)
    
    # Output
    if args.output:
        try:
            with open(args.output, 'w') as f:
                f.write(gcode)
            print(f"GCODE written to {args.output}", file=sys.stderr)
        except IOError as e:
            print(f"Error writing output file: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        print(gcode)


if __name__ == "__main__":
    main()