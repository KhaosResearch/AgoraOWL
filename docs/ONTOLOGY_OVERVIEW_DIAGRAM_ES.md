# AgoraOWL - Diagramas de Arquitectura y Capas

Este documento presenta los diagramas que reflejan la arquitectura **simétrica de 4 capas** adoptada en la versión 1.2.1, actualizados a la v1.7.0.

> **Vigencia (v1.7.0):** las capas siguen vigentes. La v1.7.0 distingue las data apps de los servicios: una `:DataApp` es software que el consumidor despliega y ejecuta (`dct:type dctype:Software`), y un servicio que corre en el proveedor es un recurso de catálogo con `dct:type dctype:Service` y `dct:conformsTo` hacia su API, con los mismos perfiles de entrada y salida. Los diagramas ya incluyen los servicios. Ver [ARCHITECTURE.md](ARCHITECTURE.md#-what-changed-in-170).

> **Vigencia (v1.6.0):** el núcleo no ha cambiado desde la v1.4.0, así que este documento sigue vigente. Las v1.5.0 y v1.6.0 solo amplían el módulo opcional de participación (roles alineados con IDSA, DSSC y Simpl-Open, y la credencial de atributos de participante): véase [participation-module.md](participation-module.md).

> **Vigencia (v1.4.0):** las 4 capas se mantienen. La v1.4.0 permite colgar los mapeos del
> dataset (estructura física única) además de la distribución, deja obsoleto `:hasProfile`,
> identifica cada especificación por su par (característica de interés, propiedad observable)
> con `owl:hasKey`, sitúa la clase de datos en los perfiles, mapeos y datasets, y hace de
> `:DataApp` también un `ids:AppResource`. Los diagramas de abajo ya lo reflejan. Ver
> [core-review-1.4.0.md](core-review-1.4.0.md).

> **Vigencia (v1.3.0):** esta arquitectura de 4 capas no ha cambiado en v1.3.0. La
> v1.3.0 añade conformidad OWL 2 DL, axiomas de disyunción y propiedades
> funcionales a nivel OWL, separa el alineamiento con terceros en un módulo
> opcional, y cierra la especificación de matchmaking con una política de
> exigencia de restricciones — ninguno de estos cambios afecta a los diagramas de
> abajo. Ver [ARCHITECTURE.md](ARCHITECTURE.md#-owl-2-dl-conformance--third-party-alignment-v130)
> y la [guía de perfilado semántico](semantic-profiling-guide.md#33-restricciones-que-no-se-pueden-evaluar-v130).

---

## 1️⃣ La Arquitectura Simétrica de 4 Capas

AgoraOWL (desde la v1.2.1) organiza la información en cuatro niveles para desacoplar totalmente la semántica de la implementación técnica.

```mermaid
graph TD
    subgraph Capa1 ["Capa 1: Semántica (Reutilizable)"]
        Spec[":DataSpecification<br/>(clave: FOI + OP)"]
        OP[":ObservableProperty"]
        FOI[":FeatureOfInterest"]
        Spec -- ":hasObservableProperty" --> OP
        Spec -- ":hasFeatureOfInterest" --> FOI
    end

    subgraph Capa2 ["Capa 2: Estructura y Vinculación (Bridge)"]
        Mapping[":FieldMapping"]
        Unit["qudt:Unit"]
        DType["rdfs:Datatype (xsd:*)"]
        ObsMetric[":ObservationMetric"]
        Mapping -- ":mapsToSpecification" --> Spec
        Mapping -- ":hasUnit" --> Unit
        Mapping -- ":hasDataType" --> DType
        Mapping -- ":hasObservationMetric" --> ObsMetric
    end

    subgraph Capa3 ["Capa 3: Técnica (DCAT-AP 3.0)"]
        DS["dcat:Dataset"]
        Dist["dcat:Distribution"]
        Res["Resolución / CRS"]
        DS -- "dcat:distribution" --> Dist
        DS -- ":hasFieldMapping (estructura única)" --> Mapping
        Dist -- ":hasFieldMapping" --> Mapping
        Dist -- "Technical Metadata" --> Res
    end

    subgraph Capa4 ["Capa 4: Requisitos y Ofertas (Profiles)"]
        App[":DataApp o servicio"]
        Prof[":DataProfile"]
        InProf[":InputProfile"]
        OutProf[":OutputProfile"]
        Cons[":DataConstraint"]
        DC["Clase de datos (BIGOWL)"]
        InProf -. "subclase de" .-> Prof
        OutProf -. "subclase de" .-> Prof
        Prof -- ":declaresDataClass" --> DC

        App -- ":hasInputProfile" --> InProf
        App -- ":hasOutputProfile" --> OutProf
        InProf -- ":hasDataSpecification" --> Spec
        InProf -- ":hasConstraint" --> Cons
        OutProf -- ":hasDataSpecification" --> Spec
    end
```

---

## 2️⃣ Jerarquía de Clases: IDSA → AgoraOWL

La versión 1.2.1 consolidó el perfilado simétrico para aplicaciones. Desde la v1.4.0, una `:DataApp` es a la vez el software (`ids:DataApp`) y el recurso de catálogo que lo ofrece (`ids:AppResource`). Un servicio que corre en el proveedor no tiene clase propia: es un `dcat:Dataset` con `dct:type dctype:Service` y usa los mismos perfiles.

```mermaid
flowchart TD
    classDef idsa fill:#bbdefb,stroke:#1565c0,stroke-width:2px
    classDef agoraowl fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px

    R["ids:Resource"]
    DR["ids:DataResource"]
    AR["ids:AppResource"]
    DA_IDSA["ids:DataApp"]

    R --> DR
    R --> AR

    DataAsset[":DataAsset"]
    DataApp[":DataApp"]
    Service["Servicio<br/>(dcat:Dataset, dctype:Service)"]
    FieldMap[":FieldMapping"]
    DataSpec[":DataSpecification"]

    subgraph Profiles ["Symmetric Profiling"]
        InProf[":InputProfile"]
        OutProf[":OutputProfile"]
    end

    DR --> DataAsset
    AR --> DataApp
    DA_IDSA --> DataApp

    DataAsset -- "hasFieldMapping" --> FieldMap
    FieldMap -- "mapsToSpecification" --> DataSpec
    DataApp -- "hasInputProfile" --> InProf
    DataApp -- "hasOutputProfile" --> OutProf
    Service -- "hasInputProfile" --> InProf
    Service -- "hasOutputProfile" --> OutProf
    InProf -- "hasDataSpecification" --> DataSpec
    OutProf -- "hasDataSpecification" --> DataSpec

    classDef dcat fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    class R,DR,AR,DA_IDSA idsa
    class Service dcat
    class DataAsset,DataApp,FieldMap,DataSpec,InProf,OutProf agoraowl
```

---

## 3️⃣ Matchmaking: Simetría entre Oferta y Demanda

Desde la v1.2.1, el matchmaking es bidireccional, permitiendo descubrir qué activos alimentan una app o un servicio y cuáles de ellos pueden procesar un activo.

```mermaid
flowchart LR
    classDef supply fill:#c8e6c9,stroke:#388e3c,stroke-width:2px
    classDef demand fill:#bbdefb,stroke:#1976d2,stroke-width:2px
    classDef bridge fill:#fff9c4,stroke:#f9a825,stroke-width:2px

    Asset["📦 DataAsset<br/>(Supply)"]
    Dist["dcat:Distribution"]
    Mapping["🔗 FieldMapping"]
    Spec["🎯 DataSpecification<br/>(clave: FOI + OP)"]

    App["⚙️ DataApp o servicio<br/>(Demand)"]
    InProf["📋 InputProfile"]
    Cons["⚠️ DataConstraint"]

    Asset -- "dcat:distribution" --> Dist
    Asset -- "hasFieldMapping (estructura única)" --> Mapping
    Dist -- "hasFieldMapping" --> Mapping
    Mapping -- "mapsToSpecification" --> Spec

    App -- "hasInputProfile" --> InProf
    InProf -- "hasDataSpecification" --> Spec
    InProf -- "hasConstraint" --> Cons

    class Asset,Dist,Mapping supply
    class App,InProf,Cons demand
    class Spec bridge
```

---

## 4️⃣ Resumen de Propiedades Clave

| Capa            | Clase          | Propiedad               | Significado                                                    |
| :-------------- | :------------- | :---------------------- | :------------------------------------------------------------- |
| **Binding**     | FieldMapping   | `:hasDataType`          | Define el tipo técnico (xsd:float, etc)                        |
| **Binding**     | FieldMapping   | `:hasObservationMetric` | Define la estadística (Media, Máximo, etc)                     |
| **Requirement** | DataConstraint | `:requiresDataType`     | **(Nuevo v1.2.1)** Exige un tipo de dato específico            |
| **Requirement** | DataConstraint | `:constraintOperator`   | **(Nuevo v1.2.1)** Operador formal (vía Vocabulario de Clases) |
| **Offer**       | OutputProfile  | `:hasDataSpecification` | **(Nuevo v1.2.1)** La App produce esta variable                |
| **Semantic**    | DataSpecification | `owl:hasKey`         | **(Nuevo v1.4.0)** Se identifica por su par (FOI, OP)          |
| **Binding**     | DataAsset / Distribution | `:hasFieldMapping` | **(v1.4.0)** El mapeo puede colgar del dataset o de una distribución |
| **Requirement** | DataProfile    | `:declaresDataClass`    | **(v1.4.0)** La clase de datos va en el perfil (puerto), no en la especificación |

---

## 🎯 Mensaje Clave

> **Sincronización Técnica y Semántica**
>
> Mientras que la v1.1.0 separaba el significado del mapeo, la **v1.2.1** permite que la demanda (Apps) y la oferta (Datasets) hablen el mismo lenguaje técnico a través de restricciones explícitas de tipos de datos y operadores formales, facilitando el encadenamiento automático de servicios en el espacio de datos.
>
> La **v1.4.0** hace reutilizables de verdad las especificaciones: una sola por par (característica de interés, propiedad observable), compartida por todos los datasets y apps, con la unidad y la clase de datos en cada uso.
