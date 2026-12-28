using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Net;
using System.Text;
using VMS.TPS.Common.Model.API;
using VMS.TPS.Common.Model.Types;

namespace ESAPIReport
{
    internal static class PlanReportBuilder
    {
        public static string Build(ScriptContext context, ExternalPlanSetup plan, IList<ClinicalGoal> clinicalGoals)
        {
            StringBuilder html = new StringBuilder();
            html.AppendLine("<!DOCTYPE html>");
            html.AppendLine("<html lang=\"es\">");
            html.AppendLine("<head>");
            html.AppendLine("<meta charset=\"utf-8\">");
            html.AppendLine("<title>Informe de plan de tratamiento</title>");
            html.AppendLine("<style>");
            html.AppendLine("body { font-family: Arial, sans-serif; margin: 2rem; color: #1f2937; }");
            html.AppendLine("h1 { margin-bottom: .25rem; }");
            html.AppendLine(".subtitle { color: #6b7280; margin-top: 0; }");
            html.AppendLine("section { margin-top: 1.5rem; }");
            html.AppendLine("table { border-collapse: collapse; width: 100%; }");
            html.AppendLine("th, td { border: 1px solid #d1d5db; padding: .45rem .6rem; text-align: left; vertical-align: top; }");
            html.AppendLine("thead th { background: #eff6ff; }");
            html.AppendLine("tbody th { background: #f9fafb; width: 28%; }");
            html.AppendLine(".passed { color: #166534; font-weight: bold; }");
            html.AppendLine(".failed { color: #b91c1c; font-weight: bold; }");
            html.AppendLine(".warning { color: #92400e; font-weight: bold; }");
            html.AppendLine(".na { color: #6b7280; }");
            html.AppendLine("footer { margin-top: 2rem; color: #6b7280; font-size: .9rem; }");
            html.AppendLine("</style>");
            html.AppendLine("</head>");
            html.AppendLine("<body>");
            html.AppendLine("<h1>Informe de plan de tratamiento</h1>");
            html.AppendLine("<p class=\"subtitle\">Plan VMAT activo · ESAPI 18</p>");

            html.AppendLine("<section>");
            html.AppendLine("<h2>Datos del plan</h2>");
            html.AppendLine("<table><tbody>");
            AppendRow(html, "Paciente", context.Patient.Id);
            AppendRow(html, "Curso", plan.Course.Id);
            AppendRow(html, "Plan", plan.Id);
            AppendRow(html, "Nombre", plan.Name);
            AppendRow(html, "Conjunto de estructuras", plan.StructureSet == null ? string.Empty : plan.StructureSet.Id);
            AppendRow(html, "Técnica", "VMAT");
            AppendRow(html, "Fracciones", plan.NumberOfFractions);
            AppendRow(html, "Dosis prescrita total", plan.TotalPrescribedDose);
            AppendRow(html, "Dosis prescrita por fracción", plan.PrescribedDosePerFraction);
            AppendRow(html, "Dosis calculada total", plan.TotalDose);
            AppendRow(html, "Dosis calculada por fracción", plan.DosePerFraction);
            AppendRow(html, "Dosis válida", plan.IsDoseValid ? "Sí" : "No");
            AppendRow(html, "Estado de aprobación", plan.ApprovalStatus);
            AppendRow(html, "Creado", plan.CreationDateTime);
            AppendRow(html, "Versión de Eclipse", context.VersionInfo);
            AppendRow(html, "Fecha de generación", DateTime.Now);
            html.AppendLine("</tbody></table>");
            html.AppendLine("</section>");

            html.AppendLine("<section>");
            html.AppendLine("<h2>Campos</h2>");
            html.AppendLine("<table>");
            html.AppendLine("<thead><tr><th>ID</th><th>Técnica</th><th>Energía</th><th>Tipo MLC</th><th>Setup</th></tr></thead>");
            html.AppendLine("<tbody>");
            foreach (Beam beam in plan.Beams.OrderBy(beam => beam.Id))
            {
                html.AppendLine("<tr>");
                AppendCell(html, beam.Id);
                AppendCell(html, beam.Technique == null ? string.Empty : beam.Technique.Id);
                AppendCell(html, beam.EnergyModeDisplayName);
                AppendCell(html, beam.MLCPlanType);
                AppendCell(html, beam.IsSetupField ? "Sí" : "No");
                html.AppendLine("</tr>");
            }
            html.AppendLine("</tbody>");
            html.AppendLine("</table>");
            html.AppendLine("</section>");

            html.AppendLine("<section>");
            html.AppendLine("<h2>Metas clínicas del plan activo</h2>");
            if (clinicalGoals == null || clinicalGoals.Count == 0)
            {
                html.AppendLine("<p>El plan activo no tiene metas clínicas asignadas.</p>");
            }
            else
            {
                html.AppendLine("<table>");
                html.AppendLine("<thead><tr><th>Estructura</th><th>Medida</th><th>Objetivo</th><th>Actual</th><th>Tolerancia</th><th>Prioridad</th><th>Resultado</th></tr></thead>");
                html.AppendLine("<tbody>");
                foreach (ClinicalGoal goal in clinicalGoals.OrderBy(goal => goal.StructureId).ThenBy(goal => goal.Priority))
                {
                    html.AppendLine("<tr>");
                    AppendCell(html, goal.StructureId);
                    AppendCell(html, goal.MeasureType);
                    AppendCell(html, FirstNotEmpty(goal.ObjectiveAsString, goal.Objective.ToString()));
                    AppendCell(html, FirstNotEmpty(goal.ActualValueAsString, goal.ActualValue.ToString(CultureInfo.CurrentCulture)));
                    AppendCell(html, FirstNotEmpty(goal.VariationAcceptableAsString, goal.VariationAcceptable.ToString(CultureInfo.CurrentCulture)));
                    AppendCell(html, goal.Priority);
                    html.AppendLine("<td class=\"" + ResultClass(goal.EvaluationResult) + "\">" + Encode(goal.EvaluationResult) + "</td>");
                    html.AppendLine("</tr>");
                }
                html.AppendLine("</tbody>");
                html.AppendLine("</table>");
            }
            html.AppendLine("</section>");

            html.AppendLine("<footer>Generado automáticamente desde el plan activo de Eclipse. Verifique la información clínica en Eclipse antes de usarla.</footer>");
            html.AppendLine("</body>");
            html.AppendLine("</html>");
            return html.ToString();
        }

        private static void AppendRow(StringBuilder html, string label, object value)
        {
            html.AppendLine("<tr><th>" + Encode(label) + "</th><td>" + Encode(value) + "</td></tr>");
        }

        private static void AppendCell(StringBuilder html, object value)
        {
            html.AppendLine("<td>" + Encode(value) + "</td>");
        }

        private static string Encode(object value)
        {
            string text = value == null ? string.Empty : Convert.ToString(value, CultureInfo.CurrentCulture);
            return WebUtility.HtmlEncode(text ?? string.Empty);
        }

        private static string FirstNotEmpty(params string[] values)
        {
            foreach (string value in values)
            {
                if (!string.IsNullOrWhiteSpace(value))
                {
                    return value;
                }
            }

            return "—";
        }

        private static string ResultClass(GoalEvalResult result)
        {
            switch (result)
            {
                case GoalEvalResult.Passed:
                    return "passed";
                case GoalEvalResult.Failed:
                    return "failed";
                case GoalEvalResult.WithinVariationAcceptable:
                    return "warning";
                default:
                    return "na";
            }
        }
    }
}
