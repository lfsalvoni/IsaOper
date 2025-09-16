#!C:\Perl\bin\perl.exe
##############################################################################
# Programa igo_drafinterface
##############################################################################
use strict;
use lib qw(G:/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Std::Fecha;
use Std::Hora;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use igo::Drafts;


my $conexionbd      = Std::BD->conecto(); 
my $conexionPortal  = Std::BD->conectoPortal();
my $txt_errores     = "";

my $igodraftaux     = igo::Drafts->new($conexionbd->conexion());

## traigo la información de calados del dia. 
(my $arregloDrafts, my $cantDrafts) = $igodraftaux->getInfoDailyDraftBerths();

## Si no hay info termina el proceso. 
if (!$cantDrafts)
{
    print "No hay cargados calados para el día de la fecha..." . $cantDrafts . "\n";
    exit;
}
print "Calados a Insertar: " . $cantDrafts . "\n";
## Si hay algo, trunco la info de la base del portal
my $queryPortal= Std::Query->new($conexionPortal->conexion());
$queryPortal->ejecuta('BEGIN TRANSACTION;'); 

my $querycons = "DELETE FROM " . $Std::Config::tablaPortalCalados . " where 
                      TO_DATE(TO_CHAR(datedraft,'YYYY-MM-DD'), 'YYYY-MM-DD') =  TO_DATE(TO_CHAR(now(), 'YYYY-MM-DD'), 'YYYY-MM-DD');";

                      
$txt_errores = $queryPortal->ejecutatran($querycons);

if ( $txt_errores)
{
    print " Se produjo un error a borrar los datos del portal.\n";
   $queryPortal->ejecuta('ROLLBACK;'); 
   exit;
}

## luego cargo la info del día en la base del portal
for (my $x_draft=0; $x_draft<$cantDrafts; $x_draft++)
{
    $txt_errores = &insertPortalDraft($arregloDrafts, $x_draft);
    if ($txt_errores )
    {
        print " ha ocurrido un error al insertar un registro en la base del portal.\n";
        $queryPortal->ejecuta('ROLLBACK;'); 
        exit;
    } else{ 
        print ".";
        $queryPortal->ejecuta('COMMIT;'); 
    }    
    
}

print "\nFin de Ejecución" ;

1;

 sub insertPortalDraft ()
 {
    my $arrDraft    = shift;
    my $indDraft    = shift;

    my $txt_errores;

    my $query = " INSERT INTO public." . $Std::Config::tablaPortalCalados . "(
	                    id,datedraft, idport, portname, 
                        idoffice, upriver, idterminal, 
                        terminalname, terminalshortname, idberth, 
                        berthname, berthshortname, sailingdraft, 
                        characteristic, orders)
	               VALUES ( 
                   nextval('igo_draftports_id_seq') "               . ", '" .
                   $arrDraft->[$indDraft]{'date'}               . "', " . 
                   $arrDraft->[$indDraft]{'IdPort'}             . ", '" . 
                   $arrDraft->[$indDraft]{'Port'}               . "' , " . 
                   $arrDraft->[$indDraft]{'Oficina'}            . ", " .
                   $arrDraft->[$indDraft]{'Upriver'}            . ", " .
                   $arrDraft->[$indDraft]{'IdTerminal'}         . ", '" .
                   $arrDraft->[$indDraft]{'Terminal'}           . "' , '" . 
                   $arrDraft->[$indDraft]{'TerminalShortname'}  . "' , '" .
                   $arrDraft->[$indDraft]{'Idberth'}            . "' , '" . 
                   $arrDraft->[$indDraft]{'Berth'}              . "', '" .
                   $arrDraft->[$indDraft]{'BerthShortname'}     . "', " . 
                   $arrDraft->[$indDraft]{'SailingDraft'}       . ", '" .
                   $arrDraft->[$indDraft]{'Characteristic'}     . "', " .
                    $arrDraft->[$indDraft]{'Orders'} .  
                  "); "  ;
     $txt_errores = $queryPortal->ejecutatran($query); 
     return $txt_errores;        
 }  
