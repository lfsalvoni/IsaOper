#!C:\perl\bin\perl.exe -w
##############################################################################
# Nombre de la Clase: 	CONFIG
# Ubicacin:		STD
# Descripcin: 		Archivo de configuracin
# Version:		1.00
# Fecha de Release:	04 de Noviembre de 2005
# Autor:		Diego Arcusin
##############################################################################
package Std::Config;

use warnings;



use CGI::Carp qw(fatalsToBrowser);

$DebugFlag 	= 'Y';	# Coloqu 'Y' para entrar en modalidad Debugging - 'N' para salir
$AjaxDebugFlag 	= 'N';	# Coloqu 'Y' para entrar en modalidad Debugging - 'N' para salir
##############################################################################
# VARIABLES DE CONFIGURACION DE BASE DE DATOS
##############################################################################
$dsndbi="DBI:ODBC:isaDesa";
##$dsndbi="DBI:ODBC:isa_produccion";
$usernamedbi="isaoper";
$passworddbi="Isa2023";
$db_schema="";

$dsndbiRemCRM="DBI:ODBC:isaCRM-Desa";
##$dsndbi="DBI:ODBC:isa_produccion";
$usernamedbiRemCRM="isaoper";
$passworddbiRemCRM="Isa-2023";


# Formatos de Fechas
$dateformato='set dateformat dmy';
$date_fmt      = "%d-%m-%Y"; #Formatos Validos: %d-%m-%Y o %m-%d-%Y o %Y-%m-%d
######$date_fmt_db   = "%Y-%m-%d"; #Formatos Validos: %d-%m-%Y o %m-%d-%Y o %Y-%m-%d
$date_fmt_db   = "%d-%m-%Y"; #Formatos Validos: %d-%m-%Y o %m-%d-%Y o %Y-%m-%d

$time_fmt      = "%H:%M";
$time_fmt_db   = "%H:%M";

# Formato de Nmeros
$decimal_char	= ".";

# Cantidad de Nmero Decimales visibles por Default
$cantdecimales = 2;

# Calculo automatico
$calculo_automatico = 'Y';

# Unidad para la generacin de documentos
$unidad_disco = 'C:';
#-----------------------------------------------------------------------------
# Definicin de Directorios
#-----------------------------------------------------------------------------
$directorioraiz		='../..';
$dirsstd			= $directorioraiz . "/std";

#-----------------------------------------------------------------------------
# URLs CGIs
#-----------------------------------------------------------------------------
$urlcgibin				="/cgi-bin";
$cgistd			= $urlcgibin . "/std";
$cgihelppopupentidad	= $cgistd . "/std_helppopupentidad.cgi";

#-----------------------------------------------------------------------------
# Definicin de Directorio Impresiones
#-----------------------------------------------------------------------------
$DirImpresiones           = $directorioraiz . "/impresiones";
$DirImpresionesOPS        = $directorioraiz . "/impresiones_ops/ar";
$DirImpresionesOPS_uk     = $directorioraiz . "/impresiones_ops/uk";
$DirImpresionesOPS_nav     = $directorioraiz . "/impresiones_ops/nav";
$DirImpresionesOPS_ush     = $directorioraiz . "/impresiones_ops/ush";
#-----------------------------------------------------------------------------
# Definicin de Template (Plantillas) de Pantallas
#-----------------------------------------------------------------------------
$tempsstd				= $dirsstd . "/plantillas";
#$templatehelppopup		= $tempsstd . "c:/servidor/isa/std/plantillas/basehelppopup.html";
$templatehelppopup		= $tempsstd . "/basehelppopup.html";

#-----------------------------------------------------------------------------
# Incluyo libreras Generales
#-----------------------------------------------------------------------------
use Std::BD;
use Std::Query;
use Std::Debug;
use Std::Parametros;
use Std::Encripto;
use Std::Sesion;
use Std::Theme;
use Std::Template;
use Std::Error;


#-----------------------------------------------------------------------------
# Definicin de Botones comunes
#-----------------------------------------------------------------------------
$BotonChicoAsignar		= $directorioraiz . "/seg/grafs/botones/iconoasignar.gif";
$BotonChicoEditar		= $directorioraiz . "/seg/grafs/botones/editar.gif";
$BotonChicoConsultar	= $directorioraiz . "/seg/grafs/botones/consultar.gif";
$BotonChicoCopiar   	= $directorioraiz . "/seg/grafs/botones/iconos/iconocopiar.gif";
$BotonChicoBorrar		= $directorioraiz . "/seg/grafs/botones/borrar.gif";
$BotonChicoCancelar		= $directorioraiz . "/seg/grafs/botones/iconocancelar.gif";
$BotonChicoCerrar		= $directorioraiz . "/seg/grafs/botones/iconocerrar.gif";
$BotonChicoSolAnteriores	= $directorioraiz . "/seg/grafs/botones/iconosolanteriores.gif";
$BotonChicoSolVigentes		= $directorioraiz . "/seg/grafs/botones/iconosolvigentes.gif";
$BotonChicoFichaAcomp		= $directorioraiz . "/seg/grafs/botones/iconofichaacomp.gif";
$BotonChicoPreciosPlanes	= $directorioraiz . "/seg/grafs/botones/iconopreciosplanes.gif";

##############################################################################
# CONFIGURACION GENERAL
##############################################################################
# Formato que tendrn los tags en las pantallas
$parsingstring='\$APARSEAR\[\'TAG\'\]';

# Path del sendmail
$mailprog = "/usr/sbin/sendmail";

# Imgen para bullet general
$bullet = "/std/bullet.gif";

# Tiempo mximo de duracin de sesin (en minutos).
$timeoutsesion = 0;

# Cantidad de Accesos histricos a programas.
$cantaccesoshistoricos = 5;

$maximoblob = 32 * 1024; ## 32 KB

$cantregxpaginahelp = 20;

#-----------------------------------------------------------------------------
# Debugging
#-----------------------------------------------------------------------------
$debugging_digikol = Std::Debug->new();

#-----------------------------------------------------------------------------
# Ambiente
#-----------------------------------------------------------------------------
$url_isa = "http://isauy-02.isa-agents.com.ar/";

#-----------------------------------------------------------------------------
# Mails
#-----------------------------------------------------------------------------

$mail_desarrollo 	= 'lsalvoni@isa-agents.com.ar'; ## desarrollo@isa-agents.com.ar
$mail_adm_web 		= 'lsalvoni@isa-agents.com.ar'; ## adm-web@isa-agents.com.ar
$mail_finance 		= 'lsalvoni@isa-agents.com.ar'; ## 'finance@isa-agents.com.ar'
$mail_da 			= 'lsalvoni@isa-agents.com.ar'; ##'disbursements@isa-agents.com.ar'
$mail_mq 			= 'lsalvoni@isa-agents.com.ar';	 ##'mquinteros@isa-agents.com.ar'
$mail_receivable	= 'lsalvoni@isa-agents.com.ar'; ##'receivable@isa-agents.com.ar'
$mail_md			= 'lsalvoni@isa-agents.com.ar'; ##'mdimenna@isa-agents.com.ar'
$mail_ire			= 'lsalvoni@isa-agents.com.ar'; ##'ire@ire-prop.com.ar'
$mail_ss			= 'lsalvoni@isa-agents.com.ar'; ##'ssperoni@isa-agents.com.ar'



###Script de redireccionamiento de pantalla y cuadro de mensaje:
$script_dialog_redirect = '<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Redirección con Mensaje</title>
    <script>
        (function() {
            var dialogMessage = "{{dialogMessage}}"; // mensaje a mostrar
            var previousPage = document.referrer;
            if (previousPage) {
                var url = new URL(previousPage);
                url.searchParams.set("jqueryDialogMsg", dialogMessage); // msg parametro url
                window.location.replace(url.href); // Redirigir inmediatamente
            } else {
                console.log("No se puede determinar la página anterior. No se redirigirá.");
            }
        })();
    </script>
</head>
<body>
</body>
</html>



';

$script_dialog_show_msg = '
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Mostrar Mensaje</title>
    <link rel="stylesheet" href="/share/scripts/jquery-ui.structure.css">
    <link rel="stylesheet" href="/share/scripts/jquery-ui.theme.css">
    <style>
    /* Estilo dialog */
    #dialog {
        position: fixed !important; /* Fixes the dialog in the viewport */
        top: 50% !important; /* Start positioning from the middle of the screen */
        left: 50% !important; /* Start positioning from the middle of the screen */
        transform: translate(-50%, -50%) !important; /* Center the dialog */
        border: 1px solid #85929e !important; /* Border style */
        padding: 1rem !important; /* Padding inside the dialog */
        border-radius: 1rem !important; /* Rounded corners */
        background-color: rgba(240, 240, 240, 1) !important; /* Background color */
        box-shadow: 0 0 10px rgba(0, 0, 0, 0.5) !important; /* Shadow effect */
        max-width: 80% !important; /* Max width of the dialog */
        box-sizing: border-box !important; /* Include padding in width/height */
        text-align: center !important; /* Center text */
        display: flex !important; /* Use Flexbox */
        align-items: center !important; /* Vertically center content */
        justify-content: center !important; /* Horizontally center content */
        height: auto !important; /* Allow height to adjust based on content */
        transition: opacity 0.1s ease-in-out !important; /* Smooth opacity transition */
        z-index: 1000 !important; /* Ensure it appears above other elements */
    }

    .ui-dialog {
        border: none !important; /* Remove default border */
        background-color: transparent !important; /* Transparent background */
        color: transparent !important; /* Transparent text color */
    }

    .ui-dialog-titlebar {
        display: none !important; /* Hide title bar */
    }

    .ui-widget-overlay {
        background: rgba(0, 0, 0, 0.5) !important; /* Semi-transparent overlay */
    }
	</style>

    <script>
        $(function() {
            var urlParams = new URLSearchParams(window.location.search);
            var dialogMessage = urlParams.get("jqueryDialogMsg"); // Obtener el mensaje del parámetro de la URL
            if (dialogMessage) {
                $("#dialog p").html(dialogMessage); // Utilizar .html() para respetar el código HTML

                $("#dialog").dialog({
                    modal: true,
                    closeOnEscape: false,
                    open: function(event, ui) {
                        $(".ui-dialog-titlebar-close", ui.dialog).hide(); // Ocultar botón de cierre
                    }
                });

                $("#dialog").dialog("open");

                setTimeout(function() {
                    $("#dialog").fadeTo(500, 0, function() {
                        $(this).dialog("close");
                    });
                }, 2000);
            }
        });
    </script>
</head>
<body>

<div id="dialog" style="border: none;">
  <p style="border: none;"></p> 
</div>

</body>
</html>
';


$script_dialog_show_msg_ok = '
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Mostrar Mensaje</title>
    <style>
        /* Estilo dialog */
        #dialog {
            display: none;
        }
    </style>
    <script>
        $(function() {
            var urlParams = new URLSearchParams(window.location.search);
            var dialogMessage = urlParams.get("jqueryDialogMsg"); // Obtener el mensaje del parámetro de la URL
            if (dialogMessage) {
                $("#dialog p").html(dialogMessage); // Utilizar .html() para respetar el código HTML

                $("#dialog").dialog({
                    modal: true,
                    buttons: {
                        "Ok": function() {
                            $(this).dialog("close");
                        }
                    },
                    open: function(event, ui) {
                        $(".ui-dialog-titlebar-close", ui.dialog).hide(); // Ocultar botón de cierre
                    }
                });

                $("#dialog").dialog("open");
            }
        });
    </script>
</head>
<body>

<div id="dialog" title="Mensaje">
  <p></p> 
</div>

</body>
</html>
';


1;
