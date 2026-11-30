# User guide

## Step 1 — Choose an X-ray image

Click the large image area. Choose **Normal** or **Pneumonia** in the example gallery and select a sample, or choose your own image from the computer. You can also drag and drop an image into the input area.

Accepted types: JPG, PNG, WEBP. Maximum image upload: 10 MB.

![Example image gallery](images/pilih-contoh.jpg)

## Step 2 — Run analysis

Click **Analisis empat skenario**. The application displays processing stages, including a resized image and AHS preview, followed by results for the four scenarios.

All model calculations happen locally on a compatible NVIDIA GPU. No Cloudflare tunnel or live website is required for installed desktop inference.

## Step 3 — Compare results

Each scenario shows one predicted class (Normal or Pneumonia), a model score for that predicted class, and a Grad-CAM visualization.

![Result for Normal example](images/hasil-normal.jpg)

![Pneumonia Grad-CAM comparison](images/hasil-pneumonia-gradcam.jpg)

### What does the score mean?

The displayed percentage is the output score of the predicted class. For example, **Normal — 99.9%** means that the binary classifier assigned a higher score to Normal for the given image. **It does not mean 99.9% certainty of a clinical diagnosis**.

### What does Grad-CAM mean?

Grad-CAM highlights image regions that influence the model's Pneumonia logit. It is an explanation of model behavior, **not** a radiologist-verified lesion location.

### Are the four models identical?

No. They are separately prepared/trained/converted as described in the [main README](../README.md#compare-the-four-scenarios). S1 does not use AHS; S2–S4 do. S3 has AMP training with an FP32 checkpoint; S4 has FP16 weights for CUDA inference.

## Privacy & limitations

Use de-identified radiographs only. This application is for academic demonstration and should not guide patient care.
