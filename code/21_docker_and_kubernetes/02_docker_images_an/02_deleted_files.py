# Docker Images and Layers: Deleted files still count

layers = [("base", 80), ("download data.zip", 500), ("rm data.zip", 0)]
print(sum(mb for _, mb in layers), "MB image, although data.zip is not visible")

# Output: 580 MB image, although data.zip is not visible. Download, use and delete in the same RUN, or use a multi-stage build.
