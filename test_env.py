#!/usr/bin/env python3
"""
Raster Master - Test Environment
"""
import sys
try:
    from OpenGL.GL import *
    from OpenGL.GLUT import *
    import numpy as np
    print("✓ All libraries imported successfully!")
    print("✓ PyOpenGL version:", sys.modules['OpenGL'].__version__)
    print("✓ NumPy version:", np.__version__)
    print("\nEnvironment is ready for Raster Master development!")
except ImportError as e:
    print(f"✗ Missing library: {e}")
    print("Please run: pip install PyOpenGL PyOpenGL-accelerate PyGLUT numpy")