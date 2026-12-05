# Original news photographs
The Arabic and English newsroom publish headlines and source links without a photo by default.
Never assume that an RSS enclosure, social preview, watermark or article credit grants permission.
Only add the publisher's original article photo after confirming the rights holder explicitly allows
reuse on Alghad Digital. Put the permitted file in `assets/news-photos/` and record it under the exact
article URL in `config/news-original-photos.json`. Required fields: `src` (site-relative local file),
`credit`, `permission_url` (public permission record), and positive pixel `width` and `height`.
Use `alt_ar` and `alt_en` for meaningful descriptions. Preserve any required notices and restrictions.
Do not use this mechanism when the required license terms cannot be honored. The morning build retains
the manually reviewed list; it does not auto-approve or download images.
