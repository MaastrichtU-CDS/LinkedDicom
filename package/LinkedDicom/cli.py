#!/usr/bin/env python

from LinkedDicom import LinkedDicom
from LinkedDicom.rt import dvh
import os
import click

OUTPUT_NAME = "linkeddicom.ttl"


def _has_results(folder):
    path = os.path.join(folder, OUTPUT_NAME)
    return os.path.isfile(path) and os.path.getsize(path) > 0


@click.command()
@click.argument('dicom-input-folder', type=click.Path(exists=True))
@click.option('-o', '--ontology-file', help='Location of ontology file to use for override.')
@click.option('-fp', '--file-persistent', is_flag=True, default=False, help='Store file path while parsing metadata.')
@click.option('--skip-existing', is_flag=True, help='Skip folders with a non-empty linkeddicom.ttl.')
def main_parse(dicom_input_folder, ontology_file, file_persistent, skip_existing=False):
    """
    Search the DICOM_INPUT_FOLDER for dicom files, and process these files.
    The resulting turtle file will be stored in linkeddicom.ttl within this folder
    """
    if skip_existing and _has_results(dicom_input_folder):
        click.echo("Skipping folder with existing linkeddicom.ttl.")
        return

    ldcm = LinkedDicom.LinkedDicom(ontology_file)

    print(f"Start processing folder {dicom_input_folder}. Depending on the folder size this might take a while.")
    
    ldcm.processFolder(
        dicom_input_folder,
        persistentStorage=file_persistent,
        skipSubfolder=_has_results if skip_existing else None,
    )

    output_location = os.path.join(dicom_input_folder, OUTPUT_NAME)
    ldcm.saveResults(output_location)
    print("Stored results in " + output_location)

@click.command()
@click.argument('ldcm-rdf-location', type=click.Path(exists=True))
@click.argument('output_location', type=click.Path(exists=False))
def calc_dvh(ldcm_rdf_location, output_location):
    dvh_factory = dvh.DVH_dicompyler(ldcm_rdf_location)
    dvh_factory.calculate_dvh(output_location)

if __name__=="__main__":
    main_parse()
