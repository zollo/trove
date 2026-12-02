{{/* Names, labels and images come from the zollo-app library chart (zollo/platform). */}}
{{- define "trove.name" -}}{{ include "zollo-app.name" . }}{{- end }}
{{- define "trove.fullname" -}}{{ include "zollo-app.fullname" . }}{{- end }}
{{- define "trove.chart" -}}{{ include "zollo-app.chart" . }}{{- end }}
{{- define "trove.labels" -}}{{ include "zollo-app.labels" . }}{{- end }}
{{/* Selector labels for one component: include "trove.selectorLabels" (list . "backend") */}}
{{- define "trove.selectorLabels" -}}{{ include "zollo-app.selectorLabels" . }}{{- end }}
{{- define "trove.tag" -}}{{ include "zollo-app.tag" . }}{{- end }}
{{- define "trove.backendImage" -}}{{ include "zollo-app.image" (list . .Values.image.backend) }}{{- end }}
{{- define "trove.frontendImage" -}}{{ include "zollo-app.image" (list . .Values.image.frontend) }}{{- end }}

{{- define "trove.secretName" -}}
{{- .Values.existingSecret | default (printf "%s-secrets" (include "trove.fullname" .)) }}
{{- end }}

{{- define "trove.postgresHost" -}}
{{- if .Values.postgresql.enabled }}
{{- printf "%s-postgres" (include "trove.fullname" .) }}
{{- else }}
{{- required "externalDatabase.host is required when postgresql.enabled is false" .Values.externalDatabase.host }}
{{- end }}
{{- end }}

{{- define "trove.postgresPort" -}}
{{- if .Values.postgresql.enabled }}5432{{ else }}{{ .Values.externalDatabase.port }}{{ end }}
{{- end }}

{{- define "trove.postgresUser" -}}
{{- if .Values.postgresql.enabled }}{{ .Values.postgresql.user }}{{ else }}{{ .Values.externalDatabase.user }}{{ end }}
{{- end }}

{{- define "trove.postgresDatabase" -}}
{{- if .Values.postgresql.enabled }}{{ .Values.postgresql.database }}{{ else }}{{ .Values.externalDatabase.database }}{{ end }}
{{- end }}

{{/* envFrom shared by the backend and the migration init container */}}
{{- define "trove.envFrom" -}}
- configMapRef:
    name: {{ include "trove.fullname" . }}-config
- secretRef:
    name: {{ include "trove.secretName" . }}
{{- end }}

{{/* Restart pods when the chart-managed config or secret changes */}}
{{- define "trove.configChecksum" -}}
checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . | sha256sum }}
{{- if not .Values.existingSecret }}
checksum/secret: {{ include (print $.Template.BasePath "/secret.yaml") . | sha256sum }}
{{- end }}
{{- end }}
