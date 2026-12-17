from setuptools import setup

setup(
    name='aymen-linreg-lab3',        
    version='1.0.0',
    author='Aymen',
    author_email='guerrouf.aymen@gmail.com',
    packages=['simple_linreg'],
    license='MIT',
    description='Simple linear regression from scratch with NumPy',
    long_description=open('README.md').read(),
    long_description_content_type='text/markdown',
    install_requires=['numpy'],
)