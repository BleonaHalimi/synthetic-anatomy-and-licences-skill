# Licence checklist for imaging data

Not legal advice. Terms change, so read them at the source each time.

## For each dataset

1. **Where are the terms?** Find the owner's page or agreement. Mirrors and cloud registries sometimes show a different licence; the owner's terms count.
2. **Data, labels and code** can each have their own licence. Check all three.
3. **Commercial use:** allowed, forbidden or not stated? Does "internal research" cover what you plan?
4. **Redistribution:** may you host the files, or must each user download them?
5. **Derived works:** may you share images, label maps, simulations or trained weights made from it? Do share-alike terms apply?
6. **Public display:** may its images appear in a paper, a website or an app?
7. **Access:** is there a registration, a data use agreement or a review? Who is bound by it?
8. **People:** is the data de-identified, and does the agreement forbid trying to identify anyone?
9. **Citation:** what must be cited, and where?

Write down the answers, the address and the date you read them. For "not stated", write "not stated", not "probably fine".

## Examples, as read in December 2026

Pointers to what to look for, not a ruling. Check each again before relying on it.

| Data | What the terms said |
| --- | --- |
| [BrainWeb](https://brainweb.bic.mni.mcgill.ca/) | No commercial terms found; the site asks for citations. Let each user download it, and ask the owners before commercial use |
| [fastMRI](https://fastmri.med.nyu.edu/) | Data agreement: internal research or education only, no redistribution without permission. A cloud registry showed a different licence |
| [TotalSegmentator MRI data](https://zenodo.org/records/14710732) | CC BY-NC-SA 2.0: non-commercial, share-alike. The model weights are a separate record with their own licence |
| SKM-TEA | Stanford research terms, non-commercial. Read the current agreement before use |

CC0 and CC BY are the easiest starting points for a product. CC BY still needs attribution.

## In the code

- Put downloads in a folder that git ignores, and check with `git status --ignored` before the first push.
- Download from the owner's address over HTTPS, without sending user details, and check size or checksum.
- Mark local-only data in its descriptor, and test that a public build refuses it.
- Remember that deleting a file in a later commit does not remove it from the git history.
