import json
import pathlib
import os
import sys
import logging

import numpy as np
import h5py
from requests import Response

from ligo.gracedb.rest import GraceDb
from ligo.gracedb.exceptions import HTTPError


logging.basicConfig(stream=sys.stdout, level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

service_url = 'https://gracedb-playground.ligo.org/api/'
query = "pipeline: aframe label: PASTRO_READY far < 1e-8"
max_results = 1
posterior_samples_file_name = "amplfi.posterior_samples.hdf5"

upload_log_message = 'Uploaded embright_inclination'
upload_file_path = 'embright_inclination.json'
file_tag = 'embright_inclination'

viewing_angle_bound_1 = 7   # deg
viewing_angle_bound_2 = 30  # deg

temp_dir_path = pathlib.Path('./embright_inclination_temp')


def log_viewing_angle_probs(gid: str):
    # pull the samples file from GraceDB for the given GID
    download_response = api.files(gid, filename=posterior_samples_file_name)
    
    # get the binary content of the samples file,
    # above return type could be Response or HTTPResponse
    if isinstance(download_response, Response):
        download_response.raise_for_status() 
        content = download_response.content
    else:
        content = download_response.read()
    
    # create a temporary hdf5 file to store the samples
    response_file_path = temp_dir_path.joinpath(f'{gid}_posterior_samples.hdf5')
    response_file = response_file_path.open('wb')
    response_file.write(content)
    response_file.close()

    # read the hdf5 dataset, get the inclination angle samples, and
    # delete the temporary file
    data = h5py.File(response_file_path)
    try:
        samples = np.rad2deg(data['posterior_samples']['inclination'])
        data.close()
        os.remove(response_file_path)
    except ValueError as e:
        # 'inclination' key may be missing
        logger.error(f"Failed for event {gid}:\n{e}")
        data.close()
        os.remove(response_file_path)
        return

    # compute the probabilities of the viewing angle being < chosen bounds
    result = compute_viewing_angle_probs(samples)

    # write the result to JSON
    result_file_path = temp_dir_path.joinpath(upload_file_path)
    result_file = result_file_path.open('w')
    json.dump(result, result_file)
    result_file.close()
    
    # upload the JSON
    upload_response = api.write_log(
        gid, 
        upload_log_message, 
        filename=result_file_path,
        tag_name=file_tag
    )
    logger.info(f'Wrote log to event {gid}')
    
    os.remove(result_file_path)
    upload_response.raise_for_status()


def compute_viewing_angle_probs(inclination_samples) -> dict:
    viewing_angle = np.min(np.stack((inclination_samples, 180 - inclination_samples), axis=-1), axis=-1)
    prob_within_bound1 = np.sum(viewing_angle < viewing_angle_bound_1) / len(viewing_angle)
    prob_within_bound2 = np.sum(viewing_angle < viewing_angle_bound_2) / len(viewing_angle)

    return {
        f"p(<{viewing_angle_bound_1})": prob_within_bound1,
        f"p(<{viewing_angle_bound_2})": prob_within_bound2
    }


if __name__ == "__main__":
    # Execute the logging/uploading over a batch of [max_results] events
    # taken from the given query
    temp_dir_path.mkdir(exist_ok=True)

    api = GraceDb(
        service_url=service_url,
    )
    event_iterator = api.events(query, max_results=max_results)

    for event in event_iterator:
        gid = event['graceid']
        try:
            log_viewing_angle_probs(gid)
        except HTTPError as e:
            logger.error(f"Request failed for event {gid}:\n{e}")

    os.rmdir(temp_dir_path)
