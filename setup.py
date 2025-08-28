import setuptools

setuptools.setup(
    name='optimus',
    version='0.0.1',
    description='Application for performing OCR on similiar file layouts automatically.',
    packages=setuptools.find_packages('src'),
    package_dir={'': 'src'})