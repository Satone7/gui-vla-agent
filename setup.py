from setuptools import setup, find_packages

setup(
    name="gui-vla-agent",
    version="0.1.0",
    description="GUI Agent Vision-Language-Action Model Framework",
    author="GUI-VLA Team",
    license="MIT",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.10",
    install_requires=[
        "torch>=2.0.0",
        "transformers>=4.40.0",
        "accelerate>=0.30.0",
        "pillow>=10.0.0",
        "pyautogui>=0.9.54",
        "opencv-python>=4.8.0",
        "numpy>=1.24.0",
        "pyyaml>=6.0",
        "tqdm>=4.66.0",
    ],
    extras_require={
        "dev": ["pytest>=8.0", "black>=24.0", "isort>=5.13", "mypy>=1.8"],
        "train": ["peft>=0.10.0", "deepspeed>=0.14.0", "wandb>=0.16.0"],
    },
    entry_points={
        "console_scripts": [
            "gui-agent=scripts.run_agent:main",
            "gui-benchmark=scripts.benchmark:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.10",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
)