# Setup, sbt and the REPL

## Summary

A Scala setup needs a compatible **JDK, Scala version and build tool**. Scala CLI is quick for small programs, while sbt is common for larger projects.

## Key Concepts

| Tool | Purpose |
|---|---|
| JDK | Compiles for and runs on the JVM |
| Scala CLI | Scripts and small projects |
| REPL | Interactive experiments |
| sbt | Builds, dependencies and tests |
| Coursier | Fetches JVM artifacts |

- In sbt, **%%** adds the Scala binary version to a dependency
- **Provided** dependencies are supplied by the runtime, such as a Spark cluster

## AWS and GCP

| Step | AWS | GCP |
|---|---|---|
| Store a JAR | S3 or CodeArtifact | Cloud Storage or Artifact Registry |
| Run a Spark JAR | EMR or Glue | Managed Service for Apache Spark |
| Build in CI | CodeBuild | Cloud Build |

## Examples

**A Scala CLI script**

```scala
val numbers = List(1, 2, 3)
println(numbers.sum)
```

**Output:** 6

**Run a script**

```text
scala-cli run hello.sc
scala-cli repl
scala-cli test .
```

**Minimal build.sbt**

```text
ThisBuild / scalaVersion := "2.13.16"

lazy val root = (project in file("."))
  .settings(
    name := "sales-pipeline",
    libraryDependencies ++= Seq(
      "org.apache.spark" %% "spark-sql" % "4.0.0" % Provided,
      "org.scalatest" %% "scalatest" % "3.2.19" % Test
    )
  )
```

Versions are examples. Match Scala and Spark to your runtime.

**Project layout**

```text
build.sbt
project/build.properties
src/main/scala/example/Main.scala
src/test/scala/example/MainSpec.scala
```

**Common sbt commands**

```text
sbt compile
sbt test
sbt run
sbt package
```

**Check the runtime**

```scala
println(scala.util.Properties.javaVersion.nonEmpty)
println(scala.util.Properties.versionNumberString.nonEmpty)
```

**Output:** true, then true

## Common Pitfalls

- Using a JDK unsupported by the chosen framework
- Mixing _2.12, _2.13 and _3 artifacts
- Packaging cluster-provided Spark libraries
- Leaving plugin and dependency versions unpinned

## Interview Questions

**1. What does %% do in sbt?**

It adds the matching Scala binary suffix to the artifact.

**2. What does Provided mean?**

The dependency is available to compile but supplied by the runtime.

**3. What is the REPL for?**

Trying small expressions interactively.

## Links

- Artifacts, Versioning and Releases
- Testing with ScalaTest
