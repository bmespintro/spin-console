from setuptools import Extension, setup

setup(
    ext_modules=[
        Extension(
            "spin_console._copy_words",
            sources=["src/spin_console/copy_words.c"],
            extra_compile_args=["-O2"],
        )
    ]
)
