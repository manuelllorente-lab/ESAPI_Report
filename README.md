# ESAPI Report

Plug-in de solo lectura para Varian Eclipse/ESAPI 18 que genera un informe HTML del plan VMAT activo.

## Funcionalidad

- Usa `context.ExternalPlanSetup` para obtener el plan activo.
- Valida que todos los campos de tratamiento sean VMAT.
- Incluye los datos del plan, los campos y las metas clínicas con su evaluación en Eclipse.
- Obtiene las metas mediante `plan.GetClinicalGoals()`.
- Guarda el informe en `%USERPROFILE%\Documents\ESAPI_Report`.

## Requisitos

- Eclipse/ESAPI 18 y el SDK de ESAPI 18.
- .NET Framework 4.8 Developer Pack.
- Visual Studio 2019 o 2022 con la carga de desarrollo de escritorio .NET.
- Permisos de escritura en la carpeta Documentos del usuario.

## Compilación

Ajuste `EsapiDir` a la carpeta `esapi\API` de su instalación de ESAPI 18 y ejecute:

```powershell
msbuild src\ESAPIReport\ESAPIReport.csproj /p:Configuration=Release /p:Platform=x64 /p:EsapiDir="C:\Program Files\Varian\Eclipse\18.0\esapi\API"
```

El ensamblado generado es `ESAPIReport.esapi.dll`.

## Uso

1. Compile el plug-in en x64.
2. Copie `ESAPIReport.esapi.dll` a la carpeta de plug-in de Eclipse.
3. Abra un paciente y seleccione un plan VMAT activo en External Beam Planning.
4. Ejecute **ESAPI Report** desde **Tools > Scripts**.
5. Abra el informe HTML generado en `Documentos\ESAPI_Report`.

## Nota clínica

El script no modifica el plan. La evaluación de las metas la proporciona Eclipse; verifique el informe antes de usarlo en la práctica clínica.
