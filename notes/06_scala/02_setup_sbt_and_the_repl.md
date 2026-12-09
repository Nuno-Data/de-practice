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

## Deep Dive

**From source to running code**

The Scala compiler produces JVM bytecode in class files. The JVM loads it and compiles hot parts to machine code while running. So a Scala application is delivered as a JAR, a zip of classes, together with its dependencies and a main class. Understanding these steps explains most errors: compile errors are from the compiler, class not found is from the classpath, and no such method is from mixed versions.

**Tools**

| Tool | Good for |
|---|---|
| Scala CLI | Scripts, learning, small tools |
| sbt | Standard builds, plugins, multi-project |
| Maven, Gradle | Companies with a Java standard |
| Mill | Simpler build definitions |

Scala CLI is the quickest way to begin: one file with the version and dependencies at the top. sbt is what most company projects use.

**Understanding build.sbt**

It is Scala code that defines settings: name, scalaVersion, libraryDependencies. The double percent sign adds the Scala binary version to the artifact name: org %% lib becomes lib_2.13. A single percent sign is for Java libraries. Choosing the wrong one is a classic resolution failure. project/build.properties fixes the sbt version and project/plugins.sbt adds plugins.

**Scopes**

Provided dependencies are needed for compiling, but the platform supplies them when running. Spark itself must be Provided for a job submitted to a cluster. If you pack Spark inside your JAR, you get a huge file and perhaps two different versions in one process. Test dependencies are visible only to tests.

**Fat JARs and shading**

An assembly JAR includes your dependencies. Two libraries may contain files with the same name, so you define a merge strategy. If your code needs a version of a library that conflicts with the one on the cluster, shading renames its packages inside your JAR. It is a strong remedy, and the right one for common conflicts such as Guava or Jackson.

**Binary compatibility**

Scala 2.12 and 2.13 libraries are not interchangeable. NoSuchMethodError or ClassNotFoundException: scala.Serializable in a cluster usually means that the JAR was built for another version. Write down Spark, Scala and Java versions together, and build against exactly the runtime's.

**The REPL and notebooks**

The read-evaluate-print loop gives quick feedback. spark-shell is a Scala REPL with a Spark session. It is good for exploring and bad as a record, because definitions may be changed invisibly. Move proven code to files with tests.

**Reproducible builds**

Fix all versions, avoid ranges and snapshots, use a lock or an internal repository, and build in CI from a clean checkout. Record the commit in the artifact. Cache dependencies in CI, since resolving them dominates build time.

**Memory and Java options**

The compiler and forked tests need memory. Newer Java versions require additional options to let Spark access internal classes: spark-submit adds them, but local tests may need them in the build. Run tests in a separate process so options are applied.

**Continuous feedback**

In sbt a tilde before a task repeats it on each change, for example testing only affected tests. Keep the sbt shell open, since starting it is slow.

**How the cross-version name is built**

```scala
def artifact(org: String, name: String, scala: String, cross: Boolean): String =
  val binary = if scala.startsWith("3") then "3" else scala.split('.').take(2).mkString(".")
  if cross then s"$org:${name}_$binary" else s"$org:$name"

println(artifact("org.apache.spark", "spark-sql", "2.13.16", true))
println(artifact("org.postgresql", "postgresql", "2.13.16", false))
```

**Output:** org.apache.spark:spark-sql_2.13, then org.postgresql:postgresql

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

## Interview Answers in Depth

**Your job compiles but fails on the cluster with NoSuchMethodError. What do you do?**

**Strong answer:** It is a version conflict at run time. I compare Scala, Spark and library versions with the cluster, look at the dependency tree and the classpath, check whether Spark was packed in, and align or shade the conflicting library. I add a test that runs the final JAR in the same image.

**Trap:** changing code until it works.

**What is the difference between % and %% in sbt?**

**Strong answer:** %% appends the Scala binary version to the artifact name, as Scala libraries are built per version. % uses the name as it is, for Java libraries.

**Why is Spark marked as provided?**

**Strong answer:** The cluster already has it. Excluding it keeps the JAR small and avoids two versions. Other dependencies are included or supplied by the platform.

## Links

- Artifacts, Versioning and Releases
- Testing with ScalaTest
