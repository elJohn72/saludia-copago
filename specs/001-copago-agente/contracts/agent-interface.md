# Agent Interface Contract

## CopayAgent.process_message

```python
def process_message(
    message: str,
    plan_id: str,
    tipo_servicio: str,  # "ambulatorio" | "emergencia"
    history: list[dict],   # [{"role": "user"|"assistant", "content": str}]
) -> AgentResponse
```

## AgentResponse

```python
@dataclass
class AgentResponse:
    chat_text: str
    copay_result: CopayResult | None
    hospitals: list[HospitalRecommendation]
    specialty_id: str | None
```

## CopayEngine.calcular

```python
def calcular(
    plan_id: str,
    tipo_servicio: str,
    specialty_id: str,
) -> CopayResult
```

## CopayEngine.recomendar

```python
def recomendar(
    plan_id: str,
    specialty_id: str,
    copago: float,
) -> list[HospitalRecommendation]
```

## CopayEngine.detect_specialty_keywords

```python
def detect_specialty_keywords(text: str) -> str  # specialty_id
```

## Invariants

- `copay_result.copago` MUST equal CopayEngine output, never LLM output
- `hospitals` sorted by `costo_total` ascending
- `costo_total = copago * hospital.factor_tarifa`
