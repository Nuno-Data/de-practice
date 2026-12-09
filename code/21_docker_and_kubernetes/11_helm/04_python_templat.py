# Helm: Python: templating idea

from string import Template

tpl = Template("replicas: $replicas\nimage: $repo:$tag")
print(tpl.substitute(replicas=3, repo="registry.example.com/etl", tag="1.4.2"))

# Output: replicas: 3, then image: registry.example.com/etl:1.4.2. Helm uses Go templates, the idea is the same.
