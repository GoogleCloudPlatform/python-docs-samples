#!/usr/bin/env python

# Copyright 2019 Google Inc. All Rights Reserved.
#
# Licensed under the Apache License, Version 2.0 (the 'License');
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# [START storage_generate_signed_url_v2]
import datetime

# [END storage_generate_signed_url_v2]
import sys

# [START storage_generate_signed_url_v2]

from google.cloud import storage


def generate_signed_url(bucket_name, blob_name):
    """Generates a v2 signed URL for downloading a blob.

    Warning: The legacy V2 signing process isn't considered secure and lacks
    the security protections of V4 signing. For stronger security, use the V4
    signing process
    (https://cloud.google.com/storage/docs/access-control/signed-urls)
    instead and migrate any existing V2 signed URL workflows to V4.

    Note that this method requires a service account key file.
    """
    # bucket_name = 'your-bucket-name'
    # blob_name = 'your-object-name'

    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(blob_name)

    # Warning: The legacy V2 signing process isn't considered secure and lacks
    # the security protections of V4 signing. For stronger security, use the
    # V4 signing process
    # (https://cloud.google.com/storage/docs/access-control/signed-urls)
    # instead and migrate any existing V2 signed URL workflows to V4.
    url = blob.generate_signed_url(
        version="v2",
        # This URL is valid for 1 hour
        expiration=datetime.timedelta(hours=1),
        # Allow GET requests using this URL.
        method="GET",
    )

    print(f"The signed url for {blob.name} is {url}")
    return url


# [END storage_generate_signed_url_v2]

if __name__ == "__main__":
    generate_signed_url(bucket_name=sys.argv[1], blob_name=sys.argv[2])
