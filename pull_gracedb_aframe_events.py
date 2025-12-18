from ligo.gracedb.rest import GraceDb
from ligo.gracedb.exceptions import HTTPError

from requests import Response


save_dir = "/home/joseph/LocalProjects/inclination_angle/aframe_posterior_samples2"
posterior_samples_file_name = "amplfi.posterior_samples.hdf5"

api = GraceDb(
    service_url='https://gracedb-playground.ligo.org/api/',
)

event_iterator = api.events(
    "pipeline: aframe label: PASTRO_READY far < 1e-8"
)

count = 0
for event in event_iterator:
    gid = event['graceid']
    try:
        response = api.files(gid, filename=posterior_samples_file_name)
        content = response.content if isinstance(response, Response) else response.read()
        
        outfile = open(f'{save_dir}/{gid}_posterior_samples.hdf5', 'wb')
        outfile.write(content)
        outfile.close()
        count += 1
    except HTTPError as e:
        print(f"Failed for event {gid}:\n{e}\n")

print(f"Downloaded {count} events successfully.")