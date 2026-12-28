using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using System.Windows.Forms;
using ESAPIReport;
using VMS.TPS.Common.Model.API;
using VMS.TPS.Common.Model.Types;

[assembly: ESAPIScript(IsWriteable = false)]

namespace VMS.TPS
{
    public class Script
    {
        public void Execute(ScriptContext context)
        {
            try
            {
                if (context == null)
                {
                    throw new ArgumentNullException("context");
                }

                ExternalPlanSetup plan = context.ExternalPlanSetup;
                if (plan == null)
                {
                    throw new InvalidOperationException("Abra un plan de haz externo en Eclipse antes de ejecutar el informe.");
                }

                if (context.Patient == null || plan.Course == null)
                {
                    throw new InvalidOperationException("El contexto no contiene un paciente y un curso válidos.");
                }

                ValidateVmatPlan(plan);

                List<ClinicalGoal> clinicalGoals = plan.GetClinicalGoals() ?? new List<ClinicalGoal>();
                string report = PlanReportBuilder.Build(context, plan, clinicalGoals);
                string reportPath = SaveReport(context, plan, report);

                MessageBox.Show(
                    "Informe generado correctamente:\n" + reportPath,
                    "ESAPI Report",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Information);
            }
            catch (Exception exception)
            {
                MessageBox.Show(
                    exception.Message,
                    "ESAPI Report",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Error);
            }
        }

        private static void ValidateVmatPlan(ExternalPlanSetup plan)
        {
            List<Beam> treatmentBeams = plan.Beams.Where(beam => !beam.IsSetupField).ToList();
            if (treatmentBeams.Count == 0)
            {
                throw new InvalidOperationException("El plan activo no contiene campos de tratamiento.");
            }

            if (treatmentBeams.Any(beam => beam.MLCPlanType != MLCPlanType.VMAT))
            {
                throw new InvalidOperationException("El plan activo no es un plan VMAT puro. Seleccione un plan VMAT en Eclipse.");
            }
        }

        private static string SaveReport(ScriptContext context, ExternalPlanSetup plan, string report)
        {
            string outputDirectory = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments),
                "ESAPI_Report");
            Directory.CreateDirectory(outputDirectory);

            string fileName = string.Format(
                CultureInfo.InvariantCulture,
                "ESAPI_Report_{0}_{1}_{2}.html",
                SanitizeFileName(context.Patient.Id),
                SanitizeFileName(plan.Id),
                DateTime.Now.ToString("yyyyMMdd_HHmmss", CultureInfo.InvariantCulture));
            string reportPath = Path.Combine(outputDirectory, fileName);

            File.WriteAllText(reportPath, report, new UTF8Encoding(true));
            return reportPath;
        }

        private static string SanitizeFileName(string value)
        {
            if (string.IsNullOrWhiteSpace(value))
            {
                return "sin_nombre";
            }

            foreach (char invalidChar in Path.GetInvalidFileNameChars())
            {
                value = value.Replace(invalidChar, '_');
            }

            return value;
        }
    }
}
