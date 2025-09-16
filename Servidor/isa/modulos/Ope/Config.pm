#!C:\perl\bin\perl.exe
#-----------------------------------------------------------------------------
# Nombre del módulo: Config
# Ubicación:		 Operaciones
# Descripción: 		 Archivo de configuración del módulo de Operaciones de ISA
# Version:			 1.00
# Fecha de Release:	 05 de agosto de 2007
# Autor:			 Diego Arcusin
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
package Ope::Config;

#-----------------------------------------------------------------------------
# Definición de CGIS
#-----------------------------------------------------------------------------
$cgioperaciones		= $Std::Config::urlcgibin . "/ope";
$cgicotizar 		= $cgioperaciones . "/ope_cotizar.cgi";
$cgicambiarestado	= $cgioperaciones . "/ope_cambiarestado.cgi";
$cgiprecios			= $cgioperaciones . "/ope_precios.cgi";
$cgiitems			= $cgioperaciones . "/ope_items.cgi";
$cgibuques          = $cgioperaciones . "/ope_buques.cgi";
$cgicalculos		= $cgioperaciones . "/ope_calculos.cgi";
$cgilisoperaciones	= $cgioperaciones . "/ope_lisoperaciones.cgi";
$cgilisfinancieros	= $cgioperaciones . "/ope_lisfinancieros.cgi";
$cgilisdisbursments = $cgioperaciones . "/ope_lisdisbursments.cgi";
$cgilisgerenciales	= $cgioperaciones . "/ope_lisgerenciales.cgi";
$cgilismovs			= $cgioperaciones . "/ope_lismovs.cgi";
$cgioperacionesigo	= $cgioperaciones . "/ope_operacionesigo.cgi";
$cgilisoperacionescargadas	= $cgioperaciones . "/ope_lisoperacionescargadas.cgi";
$cgilisadministrativos	= $cgioperaciones . "/ope_lisadministrativos.cgi";
$cgilisrecupero			= $cgioperaciones . "/ope_lisrecupero.cgi";
$cgilismovimientos	= $cgioperaciones . "/ope_lismovimientos.cgi";
$cgilisprestaciones	= $cgioperaciones . "/ope_lisprestaciones.cgi";
$cgiliscomprobantes	= $cgioperaciones . "/ope_liscomprobantes.cgi";
$cgiliscomprobantesprovee = $cgioperaciones . "/ope_lisfacturasprovee.cgi";
$cgiliscomprobantesclientes = $cgioperaciones . "/ope_lisfacturasclientes.cgi";
$cgiliquidaroperacion	= $cgioperaciones . "/ope_liquidaroperaciones.cgi";
$cgiimprimirproforma= $cgioperaciones . "/ope_imprimirproforma.cgi";
$cgiaplicar_vtas	= $cgioperaciones . "/ope_aplicarventas.cgi";
$cgiimpresion   	= $cgioperaciones . "/ope_impresion.cgi";
$cgiprofitoperacion = $cgioperaciones . "/ope_profits.cgi";
$cgiverncs			= $cgioperaciones . "/ope_verncs.cgi";
$cgiverfactsprovee	= $cgioperaciones . "/ope_verfactsprovee.cgi";
$cgicargarcomprobantes	= $cgioperaciones . "/ope_cargarcomprobantes.cgi";
$cgicargarcertificados	= $cgioperaciones . "/ope_cargarcertificados.cgi";
$cgiviewimagenes	= $cgioperaciones . "/ope_viewimagenes.cgi";
$cgidesasociardocs	= $cgioperaciones . "/ope_desasociardocs.cgi";
$cgigenerarpedidos	= $cgioperaciones . "/ope_generarpedidos.cgi";
$cgitipoprovees		= $cgioperaciones . "/ope_tipo_proveedores.cgi";
$cgiaddadelantos	= $cgioperaciones . "/ope_generaradelantos.cgi";
$cgireglas			= $cgioperaciones . "/ope_ac_reglas.cgi";
$cgiaprobaciones	= $cgioperaciones . "/ope_aprobaciones.cgi";
$cgidescargarimg	= $cgioperaciones . "/ope_descargarimagenes.cgi";
$cgiparambuques		= $cgioperaciones . "/ope_parambuques.cgi";
$cgiplandecuentas	= $cgioperaciones . "/ope_plandecuentas.cgi";
$cgilisdeudaventa	= $cgioperaciones . "/ope_lisdeudaventa.cgi";

#-----------------------------------------------------------------------------
# Definición de URLS
#-----------------------------------------------------------------------------
$urloperaciones		= '/ope';

#-----------------------------------------------------------------------------
# Definición de Directorios
#-----------------------------------------------------------------------------
$diroperaciones		= $Std::Config::directorioraiz . "/ope";
#-----------------------------------------------------------------------------
# Settings para asociar imágenes
#-----------------------------------------------------------------------------
$dirimagenes	= $Std::Config::directorioraiz . "/imagenes";
$dirimagenes_ar	= $dirimagenes . "/ar";
$dirimagenes_uk	= $dirimagenes . "/uk";
$dirimagenes_uy	= $dirimagenes . "/uy";
$dirimagenes_ch	= $dirimagenes . "/ch";	
$dirimagenes_idx= $dirimagenes . "/idx";
$dirimagenes_isb= $dirimagenes . "/isb";
$dirimagenes_sho= $dirimagenes . "/sho";								   
$dirimagenes_ush= $dirimagenes . "/ush";													  
$ext_img		= "pdf";
$dir_ar			= 'ar';				 

#-----------------------------------------------------------------------------
# Settings para asociar imágenes
#-----------------------------------------------------------------------------
$diradjuntosmails	= $Std::Config::directorioraiz . "/tmp/";

#-----------------------------------------------------------------------------
# Definición de Template (Plantillas) de Pantallas
#-----------------------------------------------------------------------------
$tempsoperaciones			= $diroperaciones . "/plantillas";

#-----------------------------------------------------------------------------
# Definición de Formularios
#-----------------------------------------------------------------------------
$formsoperaciones		= $diroperaciones   . "/plantillas";
$formcotizarinicio		= $formsoperaciones . "/cotizarinicio.html";
$formcotizarpuerto		= $formsoperaciones . "/cotizarpuerto.html";
$formcotizarpuertoreal	= $formsoperaciones . "/cotizarpuertoreal.html";
$formcotizaritem		= $formsoperaciones . "/cotizaritem.html";
$formcotizargenerales	= $formsoperaciones . "/cotizargenerales.html";
$formcotizarsolapas		= $formsoperaciones . "/cotizarsolapas.html";
$formlisoperaciones		= $formsoperaciones . "/lisoperaciones.html";
$formlisgerenciales		= $formsoperaciones . "/lisgerenciales.html";
$formlismovs			= $formsoperaciones . "/lismovs.html";
$formopsigo				= $formsoperaciones . "/opsigo.html";
$formlisoperacionescargadas	= $formsoperaciones . "/lisoperacionescargadas.html";
$formlisfinancieros		= $formsoperaciones . "/lisfinancieros.html";
$formlisdisbursments	= $formsoperaciones . "/lisdisburment.html";
$formlisadm				= $formsoperaciones . "/lisadmin.html";
$formlisadministrativos	= $formsoperaciones . "/lisadministrativos.html";
$formlisrecupero		= $formsoperaciones . "/lisrecupero.html";
$formlisprestaciones	= $formsoperaciones . "/lisprestaciones.html";
$formliscomprobantes	= $formsoperaciones . "/liscomprobantes.html";
$formliscomprobantesprovee = $formsoperaciones . "/liscomprobantesprovee.html";
$formliscomprobantescliente = $formsoperaciones . "/liscomprobantescliente.html";
$formlisfiltroops		= $formsoperaciones . "/lisfiltroops.html";
$formconsultaoc			= $formsoperaciones . "/consultaoc.html";
$formconsultapl			= $formsoperaciones . "/consultapl.html";
$formconsultalineaoc	= $formsoperaciones . "/consultalineaoc.html";
$consultatrace			= $formsoperaciones . "/consultatrace.html";
$formconsultaop		    = $formsoperaciones . "/consultaop.html";
$formconsultancs	    = $formsoperaciones . "/consultancs.html";
$formprecios			= $formsoperaciones . "/precios.html";
$formitems				= $formsoperaciones . "/items.html";
$formitemsnombrecliente	= $formsoperaciones . "/itemsnombrecliente.html";																		  
$formbuquesconsulta     = $formsoperaciones . "/buquesconsulta.html";
$formbuquesaddedit     	= $formsoperaciones . "/buquesaddedit.html";
$formbuquesview    		= $formsoperaciones . "/buquesview.html";
$formprovees			= $formsoperaciones . "/tipoprovee.html";
$formcalculos			= $formsoperaciones . "/calculos.html";
$formpresentarproforma	= $formsoperaciones . "/presentarproforma.html";
$formaplicarvtas		= $formsoperaciones . "/aplicarvtas.html";
$formaplicarfact		= $formsoperaciones . "/aplicarfact.html";
$formimpvouchers		= $formsoperaciones . "/impvouchers.html";
$formnominar			= $formsoperaciones . "/nominar.html";
$formsubmitted			= $formsoperaciones . "/submited.html";
$formcerrada			= $formsoperaciones . "/cerrada.html";
## Liquidaciones
$formliquidaroperaciones= $formsoperaciones . "/liquidaroperaciones.html";
$formliquidaropxcliente = $formsoperaciones . "/liquidaropxcliente.html";
$formliquidaresumenxope	= $formsoperaciones . "/liquidaresumenxope.html";
$formaltaajusteCli		= $formsoperaciones . "/ajusteclipreliq.html";
$formliquidarcopiar		= $formsoperaciones . "/liquidarcopia.html";				
$formlistadogenerico	= $formsoperaciones . "/listadogenerico.html";
$formaltaajuste 		= $formsoperaciones . "/ajustaritem.html";
$formajusteclienteitem	= $formsoperaciones . "/ajustarclienteitem.html";
$formprofitoperaciones  = $formsoperaciones . "/profitoperaciones.html";
$formaddimagenes		= $formsoperaciones . "/addimagenes.html";
$formaddcomprobantes	= $formsoperaciones . "/addcomprobantes.html";
$formselectcomprobante	= $formsoperaciones . "/selectcomprobante.html";
$formaddcomprobantesNC	= $formsoperaciones . "/addcomprobantesNC.html";
$formadddocumentos		= $formsoperaciones . "/adddocumentos.html";
$formaddcertificados	= $formsoperaciones . "/addcertificados.html";
$formviewimagenes		= $formsoperaciones . "/verimagenes.html";
$formadesasocdocumentos	= $formsoperaciones . "/desasociardocs.html";
$formdescarga			= $formsoperaciones . "/descargar.html";
$formparambuques		= $formsoperaciones . "/parambuques.html";
$formempresasoperaciones= $formsoperaciones . "/formempresasoperaciones.html";
$recas_navi             = $formsoperaciones . "/recas_navi.html";
#$formaasocdocumentos	= $formsoperaciones . "/asociardocs.html";
#$formaasocdocumentos2	= $formsoperaciones . "/asociardocs2.html";


## Nuevo
$formcotizaritemsprovee	= $formsoperaciones . "/cotizaritemsprovee.html";
$formvisualprefinal = $formsoperaciones . "/visualprefinal.html";
$formconsultaped			= $formsoperaciones . "/consultaped.html";
## Adelantos
$formcreoAdelantos	= $formsoperaciones . "/addadelantos.html";

$formscambioestado	= $formsoperaciones . "/cambioEstado.html";
$formscambioestado1	= $formsoperaciones . "/cambio.html";

$formsfiltrosdescarga	= $formsoperaciones . "/filtrosopdescargas.html";

## Reglas comerciales
$formreglainicio	= $formsoperaciones . "/acreglainicio.html";
$formreglaview		= $formsoperaciones . "/acreglaview.html";
$formregla			= $formsoperaciones . "/reglaitem.html";
$formreglaver		= $formsoperaciones . "/verreglaitem.html";
$formconsreglas		= $formsoperaciones . "/consreglas.html";
$formreglascliente	= $formsoperaciones . "/reglacliente.html";
## Nuevos de impresion
$formelegirimpresion = $formsoperaciones . "/eligoimpresion.html";

$formbuquegenerico	= $formsoperaciones . "/cargartbn.html";
$formbuquepopup		= $formsoperaciones . "/popupbuque.html";
$formbuquepopupTBN	= $formsoperaciones . "/popupbuquetbn.html";

## Reclamos
$formaddreclamo		= 	$formsoperaciones . "/addreclamo.html";
$formaddreclamomasivo 	= 	$formsoperaciones . "/addreclamomasivo.html";

## PlanCuentas
$formplacuentas		= 	$formsoperaciones . "/addplancuentas.html";				  

## Aprobaciones
$formfiltrosaprobaciones 	= 	$formsoperaciones . "/liscomprobantesAprob.html";
$formcompaaprob 			= 	$formsoperaciones . "/compaaprob.html";
$formcompaaprob2 			= 	$formsoperaciones . "/compaaprob2.html";
$formlisaprob				= 	$formsoperaciones . "/lisaprob.html";

## LisDeudaVenta
$formlisdeudavta1			= 	$formsoperaciones . "/lisdeuda1.html";
$formlisdeudavta2 			= 	$formsoperaciones . "/lisdeuda2.html";
#-----------------------------------------------------------------------------
# Definición de Templates (Plantillas) de Emails
#-----------------------------------------------------------------------------
$tempsmailoperaciones		= $Std::Config::directorioraiz . "/tempmails";

#-----------------------------------------------------------------------------
# OTROS
#-----------------------------------------------------------------------------
$dirarchivosexcel				= $Std::Config::directorioraiz . "/excels/";
$dirarchivosimpresionesops		= $Std::Config::directorioraiz . "/impresiones_ops/ar/";
$dirarchivosimpresionesops_uk	= $Std::Config::directorioraiz . "/impresiones_ops/uk/";
$dirarchivosimpresionesops_nav	= $Std::Config::directorioraiz . "/impresiones_ops/nav/";
$dirarchivosimpresionesops_ush	= $Std::Config::directorioraiz . "/impresiones_ops/ush/";																						
$dirarchivosPropuestas			= $Std::Config::directorioraiz . "/impresiones_prop/";
$dirarchivoscertificados		= $Std::Config::directorioraiz . "/certificados/";
#$dirarchivosimpresiones	= $Std::Config::directorioraiz . "/impresiones/";

#-----------------------------------------------------------------------------
# HASH CON CODIGOS DE PUERTOS
#-----------------------------------------------------------------------------

#
# CONFIGURACION EN ISA
#

$puertos->{'ROSARIO'}				= 'ARROS';
$puertos->{'SAN_NICOLAS'}			= 'ARSNS';
$puertos->{'SAN_LORENZO'}			= 'ARSLO';
$puertos->{'SAN_LORENZO_TIMBUES'}	= 'ALONO';
$puertos->{'SAN_LORENZO_2ND_CHANNEL'}= 'SLORE';
$puertos->{'SAN_LORENZO_NIDERA_NORTE'}	= 'SLONI';
$puertos->{'CAMPANA'}				= 'ARCMP';
$puertos->{'BUENOS_AIRES'}			= 'ARBUE';
$puertos->{'NECOCHEA'}				= 'ARNEC';
$puertos->{'BAHIA_BLANCA'}			= 'ARBHB';
$puertos->{'COMMON_ZONE'}			= 'ARZOC';
$puertos->{'ESCOBAR'}				= 'ARESC';
$puertos->{'LIMA'}					= 'ARLIM';
$puertos->{'PALMAS'}				= 'ARPAL';
$puertos->{'ZARATE'}			 	= 'ARZAE';
$puertos->{'VILLA_CONSTITUCION'} 	= 'ARVCO';
$puertos->{'GENERAL_LAGOS'} 		= 'ARGRL';
$puertos->{'RAMALLO'} 				= 'ARRAM';
$puertos->{'ALVEAR'} 				= 'ARALV';
$puertos->{'NUEVA_PALMIRA'}			= 'URNVP';
$puertos->{'MONTEVIDEO'}			= 'URMON';										   

#### TERMINALES
$terminales->{'ARSLO_AXION_ENERXY'}				= 62;
$terminales->{'ARSLO_OIL_COMBUSTIBLES'}			= 11;
$terminales->{'ARSLO_PAMPA_ENERGIA'}			= 12;
$terminales->{'ALONO_CENTRAL_TIMBUES'}			= 65;
$terminales->{'SLORE_CHACABUCO_YPF'}			= 10;
$terminales->{'ARGRL_SHELL_TERMINAL'}			= 70;
$terminales->{'ARSNS_SIDERAR'}                  = 91;
$terminales->{'ARSNS_CENTRAL_TERMICA'}			= 93;
$terminales->{'ARLIM_DELTA_DOCK'}				= 89;
$terminales->{'ARSNS_PUERTO_NUEVO'}				= 19;
$terminales->{'ARSNS_ELEVADOR'}					= 92;
$terminales->{'ARBHB_GALVAN'}					= 82;
$terminales->{'ARBHB_DREYFUS'}                  = 18;
$terminales->{'ARBHB_OMHSA'}                    = 85;
$terminales->{'ARBHB_MEGA'}                     = 83;
$terminales->{'ARROS_TPR'}                     	= 66;
$terminales->{'URNVP_NAVIOS_GRANOS'}			= 94;
$terminales->{'URNVP_NAVIOS_MINERAL'}			= 95;
$terminales->{'URNVP_TGU'}						= 96;
$terminales->{'URNVP_ANP'}						= 97;
$terminales->{'URNVP_ONTUR'}					= 98;
$terminales->{'ARSLO_VICENTIN'}					= 15;
$terminales->{'ARGRL_DRY'}						= 67;								 
$terminales->{'ARRAM_FERTZ'}					= 102;

## Cliente generico AR - COD_CLIENT = 123763
$cliente_generico_ar = 2392;

### items especiales isa_AR
$items_especiales->{'PILOTAJE_PUERTO'}			= 6197;
$items_especiales->{'PILOTAJE_RIO_DE_LA_PLATA'}	= 6195;
$items_especiales->{'PILOTAJE_RIO_PARANA'}		= 6196;
$items_especiales->{'PILOTAJE_URU'}             = 6316;	
##$items_especiales->{'HIDROVIA'}					= 6264;
$items_especiales->{'HIDROVIA'}					= 6266;
##$items_especiales->{'RIOVIA'}					= 6266;
$items_especiales->{'AGENCY_FEE'}				= 6216;
$items_especiales->{'HEADCLERK'}				= 6220;
$items_especiales->{'WATCHMEN'}					= 6246;
$items_especiales->{'MISCELANEOUS'}				= 6228;
$items_especiales->{'GARBAGE_INSPECTION'}		= 6254;
$items_especiales->{'PORTDUES'}					= 6186;
$items_especiales->{'LIGHTDUES'}				= 6187;
$items_especiales->{'TOWAGE_MAR'}				= 4680;
$items_especiales->{'TOWAGE_UPRIVER'}			= 6243;
$items_especiales->{'TAX_ON_D/C'}				= 6265;
$items_especiales->{'SHORE_GANGWAY'}			= 6235;
$items_especiales->{'MOORING'}					= 6229;
$items_especiales->{'LANCHAS'}					= 6333;
$items_especiales->{'TANKS_INSPECTION'}			= 6296;
$items_especiales->{'ANCHORAGE'}				= 6484;
$items_especiales->{'FIXEDLUMPSUM'}				= 6475;
$items_especiales->{'HOLDS_INSPECTION'}			= 6221;
$items_especiales->{'PORT_SECURITY'}			= 6311;
$items_especiales->{'CUSTOM_HOUSE'}				= 6212;
$items_especiales->{'MIGRATION_EXPENSES'}		= 6227;
$items_especiales->{'MIGRATION_EXPENSES_OUT'}	= 6474;
$items_especiales->{'SANITARY_DUES'}			= 6234;
$items_especiales->{'GAS_FREE'}					= 6218;
$items_especiales->{'OSRO_ANNEX'}				= 6483; 
$items_especiales->{'VESSEL_CLEARENCE'}			= 6362; 
$items_especiales->{'OIL_SPILL_PROTECTION'}		= 6230;



### items especiales isa_UK
$items_especiales->{'PILOTAJE_PUERTO_UK'}			= 6197;
$items_especiales->{'PILOTAJE_RIO_DE_LA_PLATA_UK'}	= 6195;
$items_especiales->{'PILOTAJE_RIO_PARANA_UK'}		= 6196;
$items_especiales->{'HIDROVIA_UK'}					= 6264;
$items_especiales->{'RIOVIA_UK'}					= 6266;
$items_especiales->{'AGENCY_FEE_UK'}				= 6216;
$items_especiales->{'MISCELANEOUS_UK'}				= 6228;
### items especiales isa_UY
$items_especiales->{'PILOTAJE_PUERTO_UY'}			= 6197;
$items_especiales->{'PILOTAJE_RIO_DE_LA_PLATA_UY'}	= 6195;
$items_especiales->{'PILOTAJE_RIO_PARANA_UY'}		= 6196;
$items_especiales->{'HIDROVIA_UY'}					= 6264;
$items_especiales->{'RIOVIA_UY'}					= 6266;
$items_especiales->{'AGENCY_FEE_UY'}				= 6216;
$items_especiales->{'MISCELANEOUS_UY'}				= 6228;
# Texto para las proformas

$txt_disclaimer1 = " Please note that this is a pro-forma disbursement account only. It is intended to be an ";
$txt_disclaimer1 .=	" estimate of the actual disbursement account and is for guidance purposes only. Whilst ";
$txt_disclaimer2 = " does take every care to ensure that the figures and information contained in the pro-forma";
$txt_disclaimer2 .= " disbursement account are as accurate as possible, the actual disbursement account may, ";
$txt_disclaimer2 .= " and often does, for various reasons beyond our control, vary from the pro-forma disbursement account.";
$txt_disclaimer2 .= " You are required and liable to pay upon demand, the full amount described and shown in the";
$txt_disclaimer2 .= " actual disbursement account. This duty exists regardless of any difference betweeen the figures";
$txt_disclaimer2 .= " in this pro-forma disbursement account and the actual disbursement account. For the avoidance";
$txt_disclaimer2 .= " of doubt, this pro-forma disbursement account is not a contractual document.";


# Cant max items por pedidos
$cant_max_items->{1} = 23; ##  isa_AR
$cant_max_items->{2} = 23; ##  isa_UK
$cant_max_items->{3} = 23; ##  isa_UY
$cant_max_items->{4} = 23; ##  isa_CH
$cant_max_items->{5} = 23; ##  INDENIX
$cant_max_items->{6} = 21; ##  Indep_UY
$cant_max_items->{7} = 30; ##  navijet
$cant_max_items->{8} = 30; ## navijet_UY									 
$cant_max_items->{10} = 30; ## cruising_ush															  

# Prefijos de tipos de imagenes

$pre_img_dig 	= 'D'; ## digitalizador
$pre_img_web 	= 'W'; ## comp web
$pre_img_et 	= 'E'; ## etiquetas sin letra
$pre_img_nci 	= 'N'; ## notas credito
$pre_img_mis 	= 'M'; ## miscellaneus - archivos que no siguen ningun orden

# Valores usados para la logica de carpetas de imagenes

$sequence_limit 	= 1000000;
$right_zeros 		= '0000';
$folder_interval	= 20000;
$navi_start_number	= 7000000;

1;
