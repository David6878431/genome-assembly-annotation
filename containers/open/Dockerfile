# Independently rebuilt environment. No layer is inherited from a course image.
FROM mambaorg/micromamba:2.10.0@sha256:e1476182cd40eb1f7c0cfae4adec9bfd78f3d7f05c61368306abfdc8939c1198
ARG PROFILE=assembly
ARG REVISION=unknown
USER root
COPY containers/open/${PROFILE}.yml /tmp/environment.yml
RUN micromamba install --yes --name base --file /tmp/environment.yml --strict-channel-priority && micromamba clean --all --yes
ENV PATH=/opt/conda/bin:/usr/local/bin:/usr/bin:/bin
ENV PIPELINE_PYTHON=/opt/conda/bin/python
COPY . /opt/genome-assembly-annotation
RUN /opt/conda/bin/python -m pip install --no-deps --no-build-isolation /opt/genome-assembly-annotation && \
    mkdir -p /work/analysis /work/data /work/database /opt/gaa-tools /usr/local/share/gaa && \
    printf 'export PATH=/opt/conda/bin:/usr/local/bin:$PATH\n' > /etc/profile.d/gaa.sh && \
    /opt/conda/bin/python /opt/genome-assembly-annotation/containers/open/configure_paths.py && \
    /opt/conda/bin/python /opt/genome-assembly-annotation/containers/open/audit_environment.py > /usr/local/share/gaa/environment-manifest.json && \
    micromamba list --explicit --name base > /usr/local/share/gaa/conda-linux-64.explicit.txt
LABEL org.opencontainers.image.title="Genome Assembly and Annotation open runtime"
LABEL org.opencontainers.image.source="https://github.com/David6878431/genome-assembly-annotation"
LABEL org.opencontainers.image.revision=$REVISION
LABEL org.opencontainers.image.description="Fresh open runtime; database downloads and additional legacy stages are separate"
LABEL org.opencontainers.image.documentation="https://github.com/David6878431/genome-assembly-annotation/tree/main/containers/open"
WORKDIR /work/analysis
CMD ["/bin/bash"]
