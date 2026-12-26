# build the jar with the JDK, run it on the smaller JRE
FROM eclipse-temurin:25-jdk AS build
WORKDIR /app
COPY . .
RUN sh ./gradlew bootJar --no-daemon

FROM eclipse-temurin:25-jre
WORKDIR /app
COPY --from=build /app/build/libs/*.jar app.jar
CMD ["java", "-jar", "app.jar"]
