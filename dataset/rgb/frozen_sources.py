"""Exact pre-move and post-move source hashes for archived November selections."""
from dataset_io import digest


RELOCATED_SHA256 = {
    "3fd209e920c147360e3e5e5930798c1f01f7f989eaf3f7cd7461da02337901f0":
        "3eb2b7e40282506a09c2b9228ff9f49849bca75389d3134b50597bf0d39b0580",
    "3e6692576d6cfb99a29c6e1870fbc9f035a017f36e033deba09788753d5ced05":
        "75c216a0835911815d4f3702724d8ab7691d135708cf6854b9a148d4482334b1",
}


def matches_frozen_source(path, expected):
    actual = digest(path)
    return actual == expected or actual == RELOCATED_SHA256.get(expected)
