FROM debian:stable-slim
RUN apt-get update && apt-get -y install \ 
    cowsay \ 
    procps \ 
    iputils-ping \
    dnsutils \
    curl \
    && apt-get clean

WORKDIR /app

COPY rovarsprak.sh .

ENTRYPOINT ["/usr/games/cowsay"]
CMD ["Hej alla! Docker fungerar!"]

# CMD ["/usr/games/cowsay", "Hej alla! Docker fungerar!"]


