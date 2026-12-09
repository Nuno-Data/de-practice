# Writing Dockerfiles: Kubernetes command and args against the image

image = {"entrypoint": ["python", "-m", "pipeline"], "cmd": ["--help"]}

def final(image, command=None, args=None):
    return (command or image["entrypoint"]) + (args if args is not None else ([] if command else image["cmd"]))

print(final(image), final(image, args=["--date", "2026-12-01"]), final(image, command=["bash"]), sep="\n")

# Output: ['python', '-m', 'pipeline', '--help'], then ['python', '-m', 'pipeline', '--date', '2026-12-01'], then ['bash']. Setting command drops both the image's ENTRYPOINT and CMD.
