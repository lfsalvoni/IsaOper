#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use Date::Simple('date','today','ymd');
use CGI;
use Std::Config;
use Tango::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Ope::Config;
use Ope::OpeListado;
use Ope::Operacion;
use Ope::ProveedorBuque;
use Ope::Sucursal;
use Ope::Cliente;
use Std::HTMLObject;
use Tango::Recibo;
use Spreadsheet::WriteExcel;
use Excel::Writer::XLSX;
use MIME::QuotedPrint;
use MIME::Base64;
use Ope::Cliente;
use CGI::Carp qw(fatalsToBrowser);

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="lismovs";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_operacion_input	= $param->getparam("id");
my $id_sucursal_input	= $param->getparam("id_sucursal");
my $id_puerto_input		= $param->getparam("puerto");
my $cliente				= $param->getparam("cliente");
my $action				= $param->getparam("action");

if (!($action))
	{$action = "filtros";}

my $q;

if ($action eq "listar"){
	$q = CGI->new;
}
# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";
my $arreglooperaciones ;
my $cantoperaciones = 0;


if ($forminput->getfield('id_sucursal'))
	{$id_sucursal_input = $forminput->getfield('id_sucursal');}	
	


&PresentoPantalla($action, $txt_errores);
	
exit 1;

sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";
	if ($action eq "filtros")
		{
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formlismovs);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
					

			#==== Nro Operacion
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nro_ext_operacion');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='10';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			##$campoaux->setproperty('validacion','natural');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'nro_ext_operacion'}	= $campoaux->gethtml();
			
			my $v_combo_buques 		= Std::ComboTabla->new($conexionbd->conexion(),'buque', 'isa_buques' , 'id_buque', 'nombre', $forminput->getfield('buque'),'','');
			my $v_combo_estados 	= &ArmoComboEstados('id_estado', $forminput->getfield('id_estado'));
			my $v_combo_salida		= &armocombosalida('salida',    $forminput->getfield('salida'));
			
			$camposform->{'buque'}	        = $v_combo_buques->gethtml('Y');
			$camposform->{'id_estado'}      = $v_combo_estados->gethtml('Y');
			$camposform->{'salida'}    		= $v_combo_salida->gethtml();
			$camposform->{'script_campos'}  = &armoJavaScript;

			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal_input); 
			
			my $v_sucursal_comprobante = $sucursal_aux->armoComboSucursales($usuario->getProperty('id_usuario'), '', 'id_sucursal_comprobante', 1);
			$camposform->{'id_sucursal_comprobante'} .= $v_sucursal_comprobante->gethtml();
			my $v_sucursal = $sucursal_aux->armoComboSucursalesMultiple($usuario->getProperty('id_usuario'), '(1,7,10)', 'id_sucursal');
			$camposform->{'id_sucursal'} = $v_sucursal->gethtml();
		
			my $v_cliente = $sucursal_aux->armoComboClientesTodos($usuario->getProperty('id_usuario'), 'cliente', 1);
			$camposform->{'cliente'} = $v_cliente->gethtml();

			#==== fecha_desde 
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_desde');
			$campoaux->setproperty('value',$forminput->getfield('fecha_desde'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_desde'}	= $campoaux->gethtml();
						#==== fecha_hasta 
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_hasta');
			$campoaux->setproperty('value',$forminput->getfield('fecha_hasta'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_hasta'}	= $campoaux->gethtml();
			
			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Operaciones');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgilismovs . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		} elsif ($action eq "listar")
		{			
		
			my $resultado =&listoOperacionesMovimientos($q);	
			if ( $q->param('salida') eq 'EX') {
			
				$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";
			} else	{
				$pantalla=$resultado;
			}
					

		}  else
		{ $pantalla = "Acción Inválida";}
		
		#===== ARMO PANTALLA

	    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	    $mensaje->setusuario($usuario);
    	$mensaje->settitulo('Listados de Movimientos');
    	$mensaje->setcuerpo($pantalla);
    	$mensaje->mostrar();
		
	return 1;
}
	
	


###########################################
# Listado Completo de Movimientos x operacion
###########################################
sub listoOperacionesMovimientos(){

##$forminput->getfield('cliente')

    my $forminput	        = shift;
    
    my $sep_campo		    = "\t";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";	
    my $cliente_aux	="";	
    my $cod_client	= "";	
	my $opelistaux;
	$Std::Config::debugging_digikol->ShowOnDebug('**---------------------------- LISTADO MOVIMIENTOS -------------------------** <br>');
    
    # if ( $forminput->getfield('salida') eq 'EX'){
		# $listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
		# $listado_html .= "<tr>\n";
		# $listado_html .= armoEncabezadoTablaMovimientos($listado_html, 'FULL');
	# }    
    # else { 
        # Imprime el tabla en pantalla
		$listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
		$listado_html .= "<tr>\n";
		$listado_html .= armoEncabezadoTablaMovimientos($listado_html, 'FULL');
	###}    
	
	my $fechaaux = Std::Fecha->new();
	
	my @cod_client;
	
	my $tiene_cliente;
	
		
	my @cliente   = $forminput->param('cliente');
	
	
	foreach ( @cliente ) {
		my $cod_client =  $_;
		if ($_ ne '0' and $_ ne ''){
			$tiene_cliente = 1;
			push(@cod_client, "'".$cod_client."'");
		}
	}

	my @id_sucursal_array;
	
	my $tiene_sucursal;
	
		
	my @id_sucursal   = $forminput->param('id_sucursal');
	
	
	foreach ( @id_sucursal ) {
		my $id_sucursal_array =  $_;
		if ($_ ne '0' and $_ ne ''){
			$tiene_sucursal = 1;
			push(@id_sucursal_array, "'".$id_sucursal_array."'");
		}
	}	
 		
	my @estado   = $forminput->param('id_estado');
	my @id_estado;
	my $tiene_estado;
	
	foreach ( @estado ) {
		if ($_){
			$tiene_estado = 1;
			$_ = "'$_'";
			push(@id_estado, $_);
		}
	}

	my $queryst = "";

	if ($forminput->param('id_sucursal_comprobante'))
	{
		
		my $sucursal_aux		= Ope::Sucursal->new($conexionbd->conexion(), 
									$forminput->param('id_sucursal_comprobante'));
		
		
		##Armo la query que trae todos los datos de tango
		$queryst.="
				SELECT  ".$forminput->param('id_sucursal_comprobante')." as id_sucursal,
					mov.COD_CLASIF,
					ict.COD_CLIENT,
					RAZON_SOCI as desc_cliente,
					T_COMP,
					N_COMP,
					case when op.fecha_entrada_real is null then convert(varchar(10), op.fecha_entrada_programada, 105) else convert(varchar(10), op.fecha_entrada_real, 105) end as ETA,
					" . $fechaaux->getSqlServerSelect('FECHA_EMIS', 'FECHA_EMIS') . ",
					COTIZ,
					ESTADO, est.id_estado as ESTADO_OPE,
					cab.id_operacion,
					CASE WHEN t_comp in ('N/C', 'NCI', 'REC') THEN unidades * ( -1) ELSE unidades END as unidades,
					CASE WHEN t_comp in ('N/C', 'NCI', 'REC') THEN importe * ( -1)  ELSE importe END as pesos,
					v.NOMBRE_VEN as vendedor
				FROM ".$sucursal_aux->getProperty('dblink')."GVA12 mov
						JOIN isa.dbo.isa_operaciones_cab cab on cab.nro_ext_operacion COLLATE Modern_Spanish_CI_AI = mov.COD_CLASIF
						JOIN ".$sucursal_aux->getProperty('dblink')."GVA14 ict on ict.COD_CLIENT = mov.COD_CLIENT
						LEFT JOIN isa.dbo.isa_operaciones_puertos op on cab.id_operacion = op.id_operacion and op.parada = 1
						LEFT JOIN ".$sucursal_aux->getProperty('dblink')."GVA23 v ON ( mov.COD_VENDED = v.COD_VENDED ) 
						LEFT JOIN (select a.id_operacion, a.id_estado from isa.dbo.isa_operaciones_evolucion a
									join (select max (fecha) as fecha, id_operacion from isa.dbo.isa_operaciones_evolucion group by id_operacion)
									b on a.id_operacion = b.id_operacion and a.fecha = b.fecha) est on cab.id_operacion = est.id_operacion
				WHERE estado in ('PEN',	  'CTA',  'IMP',  'ANU',  'CAN', 'PAG')
					AND mov.cod_clasif is not null 
					AND mov.cod_clasif != ''";
					
		if ($tiene_cliente)
			{$queryst.=" AND ict.RAZON_SOCI+ict.COD_CLIENT COLLATE Modern_Spanish_CI_AI in (" . join(',', @cod_client)   . ") " ;}	
		if ($forminput->param('nro_ext_operacion') ne "")
			{$queryst.="    AND mov.COD_CLASIF like '" . $forminput->param('nro_ext_operacion') . "' ";}
		if ( $forminput->param('cb_pendientes') eq "Y"){
			$queryst.=" and estado in ('PEN','CTA', 'PAG') " ;
		}
		if ($tiene_estado){
			$queryst.=" and est.id_estado in (" . join(',', @id_estado)   . ") " ;
		}
		if ($forminput->param('id_sucursal') ne "1")
			{$queryst.="  AND cab.id_sucursal  in (" . join(',', @id_sucursal_array)   . ") ";}
		if ($forminput->param('buque') ne "")
			{$queryst.="  AND cab.id_buque = " . $forminput->param('buque');}
		if ($forminput->param('fecha_desde') ne "" and $forminput->param('fecha_hasta') ne ""){
			$queryst.=" and (fecha_emis BETWEEN '".$forminput->param('fecha_desde')."' AND '".$forminput->param('fecha_hasta')."')";
		}elsif ($forminput->param('fecha_desde') ne ""){
			$queryst.=" and fecha_emis >= '".$forminput->param('fecha_desde')."' ";
		}elsif ($forminput->param('fecha_hasta') ne ""){
			$queryst.=" and fecha_emis <= '".$forminput->param('fecha_hasta')."' ";
		}
	
		$queryst.="order by mov.cod_clasif,  cod_client, RAZON_SOCI ";
	}else{
		
		##Armo la query que trae todos los datos de tango
		$queryst ="
				SELECT  1 as id_sucursal,
					mov.COD_CLASIF,
					ict.COD_CLIENT,
					RAZON_SOCI as desc_cliente,
					T_COMP,
					N_COMP,
					case when op.fecha_entrada_real is null then convert(varchar(10), op.fecha_entrada_programada, 105) else convert(varchar(10), op.fecha_entrada_real, 105) end as ETA,
					" . $fechaaux->getSqlServerSelect('FECHA_EMIS', 'FECHA_EMIS') . ",
					COTIZ,
					ESTADO, est.id_estado as ESTADO_OPE,
					cab.id_operacion,
					CASE WHEN t_comp in ('N/C', 'NCI', 'REC') THEN unidades * ( -1) ELSE unidades END as unidades,
					CASE WHEN t_comp in ('N/C', 'NCI', 'REC') THEN importe * ( -1)  ELSE importe END as pesos,
					v.NOMBRE_VEN as vendedor
				FROM isa_2005_solo_informes.dbo.GVA12 mov
						JOIN isa.dbo.isa_operaciones_cab cab on cab.nro_ext_operacion COLLATE Modern_Spanish_CI_AI = mov.COD_CLASIF
						JOIN isa_2005_solo_informes.dbo.GVA14 ict on ict.COD_CLIENT = mov.COD_CLIENT
						LEFT JOIN isa.dbo.isa_operaciones_puertos op on cab.id_operacion = op.id_operacion and op.parada = 1
						LEFT JOIN isa_2005_solo_informes.dbo.GVA23 v ON ( mov.COD_VENDED = v.COD_VENDED ) 
						LEFT JOIN (select a.id_operacion, a.id_estado from isa.dbo.isa_operaciones_evolucion a
									join (select max (fecha) as fecha, id_operacion from isa.dbo.isa_operaciones_evolucion group by id_operacion)
									b on a.id_operacion = b.id_operacion and a.fecha = b.fecha) est on cab.id_operacion = est.id_operacion
				WHERE estado in ('PEN',	  'CTA',  'IMP',  'ANU',  'CAN', 'PAG')
					AND mov.cod_clasif is not null 
					AND mov.cod_clasif != ''";
					
		if ($tiene_cliente)
			{$queryst.=" AND ict.RAZON_SOCI+ict.COD_CLIENT COLLATE Modern_Spanish_CI_AI in (" . join(',', @cod_client)   . ") " ;}	
		if ($forminput->param('nro_ext_operacion') ne "")
			{$queryst.="    AND mov.COD_CLASIF like '" . $forminput->param('nro_ext_operacion') . "' ";}
		if ( $forminput->param('cb_pendientes') eq "Y"){
			$queryst.=" and estado in ('PEN','CTA', 'PAG') " ;
		}
		if ($tiene_estado){
			$queryst.=" and est.id_estado in (" . join(',', @id_estado)   . ") " ;
		}
		if ($forminput->param('id_sucursal'))
			{$queryst.="  AND cab.id_sucursal  in (" . join(',', @id_sucursal_array)   . ") ";}
		if ($forminput->param('buque') ne "")
			{$queryst.="  AND cab.id_buque = " . $forminput->param('buque');}
		if ($forminput->param('fecha_desde') ne "" and $forminput->param('fecha_hasta') ne ""){
			$queryst.=" and (fecha_emis BETWEEN '".$forminput->param('fecha_desde')."' AND '".$forminput->param('fecha_hasta')."')";
		}elsif ($forminput->param('fecha_desde') ne ""){
			$queryst.=" and fecha_emis >= '".$forminput->param('fecha_desde')."' ";
		}elsif ($forminput->param('fecha_hasta') ne ""){
			$queryst.=" and fecha_emis <= '".$forminput->param('fecha_hasta')."' ";
		}
			
	
		$queryst.="UNION ALL
		
				SELECT   2 as id_sucursal,
					mov.COD_CLASIF,
					ict.COD_CLIENT,
					RAZON_SOCI as desc_cliente,
					T_COMP,
					N_COMP,
					case when op.fecha_entrada_real is null then convert(varchar(10), op.fecha_entrada_programada, 105) else convert(varchar(10), op.fecha_entrada_real, 105) end as ETA,
					" . $fechaaux->getSqlServerSelect('FECHA_EMIS', 'FECHA_EMIS') . ",
					COTIZ,
					ESTADO, est.id_estado as ESTADO_OPE,
					cab.id_operacion,
					CASE WHEN t_comp in ('N/C', 'NCI', 'REC') THEN unidades * ( -1) ELSE unidades END as unidades,
					CASE WHEN t_comp in ('N/C', 'NCI', 'REC') THEN importe * ( -1)  ELSE importe END as pesos,
					v.NOMBRE_VEN as vendedor
				FROM isa_UK.dbo.GVA12 mov
					join isa.dbo.isa_operaciones_cab cab on cab.nro_ext_operacion COLLATE Modern_Spanish_CI_AI = mov.COD_CLASIF
					join isa_UK.dbo.GVA14 ict on ict.COD_CLIENT = mov.COD_CLIENT
					LEFT JOIN isa.dbo.isa_operaciones_puertos op on cab.id_operacion = op.id_operacion and op.parada = 1
					LEFT JOIN isa_UK.dbo.GVA23 v ON ( mov.COD_VENDED = v.COD_VENDED )
					LEFT JOIN (select a.id_operacion, a.id_estado from isa.dbo.isa_operaciones_evolucion a
								join (select max (fecha) as fecha, id_operacion from isa.dbo.isa_operaciones_evolucion group by id_operacion)
								b on a.id_operacion = b.id_operacion and a.fecha = b.fecha) est on cab.id_operacion = est.id_operacion				
				WHERE estado in ('PEN',	  'CTA',  'IMP',  'ANU',  'CAN', 'PAG') 
					AND mov.cod_clasif is not null 
					AND mov.cod_clasif != ''";
		
		if ($tiene_cliente)
			{$queryst.=" AND ict.RAZON_SOCI+ict.COD_CLIENT COLLATE Modern_Spanish_CI_AI in (" . join(',', @cod_client)   . ") " ;}	
		if ($forminput->param('nro_ext_operacion') ne "")
			{$queryst.="    AND mov.COD_CLASIF like '" . $forminput->param('nro_ext_operacion') . "' ";}
		if ( $forminput->param('cb_pendientes') eq "Y"){
			$queryst.=" and estado in ('PEN','CTA', 'PAG') " ;
		}
		if ($tiene_estado){
			$queryst.=" and est.id_estado in (" . join(',', @id_estado)   . ") " ;
		}
		
		if ($forminput->param('id_sucursal'))
			{$queryst.="  AND cab.id_sucursal  in (" . join(',', @id_sucursal_array)   . ") ";}
		if ($forminput->param('buque') ne "")
			{$queryst.="  AND cab.id_buque = " . $forminput->param('buque');}
		if ($forminput->param('fecha_desde') ne "" and $forminput->param('fecha_hasta') ne ""){
			$queryst.=" and (fecha_emis BETWEEN '".$forminput->param('fecha_desde')."' AND '".$forminput->param('fecha_hasta')."')";
		}elsif ($forminput->param('fecha_desde') ne ""){
			$queryst.=" and fecha_emis >= '".$forminput->param('fecha_desde')."' ";
		}elsif ($forminput->param('fecha_hasta') ne ""){
			$queryst.=" and fecha_emis <= '".$forminput->param('fecha_hasta')."' ";
		}
		$queryst.="UNION ALL
		
				SELECT   3 as id_sucursal,
					mov.COD_CLASIF,
					ict.COD_CLIENT,
					RAZON_SOCI as desc_cliente,
					T_COMP,
					N_COMP,
					case when op.fecha_entrada_real is null then convert(varchar(10), op.fecha_entrada_programada, 105) else convert(varchar(10), op.fecha_entrada_real, 105) end as ETA,
					" . $fechaaux->getSqlServerSelect('FECHA_EMIS', 'FECHA_EMIS') . ",
					COTIZ,
					ESTADO, est.id_estado as ESTADO_OPE,
					cab.id_operacion,
					CASE WHEN t_comp in ('N/C', 'NCI', 'REC') THEN unidades * ( -1) ELSE unidades END as unidades,
					CASE WHEN t_comp in ('N/C', 'NCI', 'REC') THEN importe * ( -1)  ELSE importe END as pesos,
					v.NOMBRE_VEN as vendedor
				FROM isa_UY.dbo.GVA12 mov
					join isa.dbo.isa_operaciones_cab cab on cab.nro_ext_operacion COLLATE Modern_Spanish_CI_AI = mov.COD_CLASIF
					join isa_UY.dbo.GVA14 ict on ict.COD_CLIENT = mov.COD_CLIENT
					LEFT JOIN isa.dbo.isa_operaciones_puertos op on cab.id_operacion = op.id_operacion and op.parada = 1
					LEFT JOIN isa_UY.dbo.GVA23 v ON ( mov.COD_VENDED = v.COD_VENDED ) 
					LEFT JOIN (select a.id_operacion, a.id_estado from isa.dbo.isa_operaciones_evolucion a
								join (select max (fecha) as fecha, id_operacion from isa.dbo.isa_operaciones_evolucion group by id_operacion)
								b on a.id_operacion = b.id_operacion and a.fecha = b.fecha) est on cab.id_operacion = est.id_operacion
				WHERE estado in ('PEN',	  'CTA',  'IMP',  'ANU',  'CAN', 'PAG') 
					AND mov.cod_clasif is not null 
					AND mov.cod_clasif != ''";
		
		if ($tiene_cliente)
			{$queryst.=" AND ict.RAZON_SOCI+ict.COD_CLIENT COLLATE Modern_Spanish_CI_AI in (" . join(',', @cod_client)   . ") " ;}
		if ($forminput->param('nro_ext_operacion') ne "")
			{$queryst.="    AND mov.COD_CLASIF like '" . $forminput->param('nro_ext_operacion') . "' ";}
		if ( $forminput->param('cb_pendientes') eq "Y"){
			$queryst.=" and estado in ('PEN','CTA', 'PAG') " ;
		}
		if ($tiene_estado){
			$queryst.=" and est.id_estado in (" . join(',', @id_estado)   . ") " ;
		}
		
		if ($forminput->param('id_sucursal'))
			{$queryst.="  AND cab.id_sucursal  in (" . join(',', @id_sucursal_array)   . ") ";}
		if ($forminput->param('buque') ne "")
			{$queryst.="  AND cab.id_buque = " . $forminput->param('buque');}
		if ($forminput->param('fecha_desde') ne "" and $forminput->param('fecha_hasta') ne ""){
			$queryst.=" and (fecha_emis BETWEEN '".$forminput->param('fecha_desde')."' AND '".$forminput->param('fecha_hasta')."')";
		}elsif ($forminput->param('fecha_desde') ne ""){
			$queryst.=" and fecha_emis >= '".$forminput->param('fecha_desde')."' ";
		}elsif ($forminput->param('fecha_hasta') ne ""){
			$queryst.=" and fecha_emis <= '".$forminput->param('fecha_hasta')."' ";
		}
		$queryst.="UNION ALL
		
				SELECT   4 as id_sucursal,
					mov.COD_CLASIF,
					ict.COD_CLIENT,
					RAZON_SOCI as desc_cliente,
					T_COMP,
					N_COMP,
					case when op.fecha_entrada_real is null then convert(varchar(10), op.fecha_entrada_programada, 105) else convert(varchar(10), op.fecha_entrada_real, 105) end as ETA,
					" . $fechaaux->getSqlServerSelect('FECHA_EMIS', 'FECHA_EMIS') . ",
					COTIZ,
					ESTADO, est.id_estado as ESTADO_OPE,
					cab.id_operacion,
					CASE WHEN t_comp in ('N/C', 'NCI', 'REC') THEN unidades * ( -1) ELSE unidades END as unidades,
					CASE WHEN t_comp in ('N/C', 'NCI', 'REC') THEN importe * ( -1)  ELSE importe END as pesos,
					v.NOMBRE_VEN as vendedor
				FROM isa_CH.dbo.GVA12 mov
					join isa.dbo.isa_operaciones_cab cab on cab.nro_ext_operacion COLLATE Modern_Spanish_CI_AI = mov.COD_CLASIF
					join isa_CH.dbo.GVA14 ict on ict.COD_CLIENT = mov.COD_CLIENT
					LEFT JOIN isa.dbo.isa_operaciones_puertos op on cab.id_operacion = op.id_operacion and op.parada = 1
					LEFT JOIN isa_CH.dbo.GVA23 v ON ( mov.COD_VENDED = v.COD_VENDED ) 
					LEFT JOIN (select a.id_operacion, a.id_estado from isa.dbo.isa_operaciones_evolucion a
								join (select max (fecha) as fecha, id_operacion from isa.dbo.isa_operaciones_evolucion group by id_operacion)
								b on a.id_operacion = b.id_operacion and a.fecha = b.fecha) est on cab.id_operacion = est.id_operacion
				WHERE estado in ('PEN',	  'CTA',  'IMP',  'ANU',  'CAN', 'PAG') 
					AND mov.cod_clasif is not null 
					AND mov.cod_clasif != ''";
		
		if ($tiene_cliente)
			{$queryst.=" AND ict.RAZON_SOCI+ict.COD_CLIENT COLLATE Modern_Spanish_CI_AI in (" . join(',', @cod_client)   . ") " ;}
		if ($forminput->param('nro_ext_operacion') ne "")
			{$queryst.="    AND mov.COD_CLASIF like '" . $forminput->param('nro_ext_operacion') . "' ";}
		if ( $forminput->param('cb_pendientes') eq "Y"){
			$queryst.=" and estado in ('PEN','CTA', 'PAG') " ;
		}
		if ($tiene_estado){
			$queryst.=" and est.id_estado in (" . join(',', @id_estado)   . ") " ;
		}
		
		if ($forminput->param('id_sucursal'))
			{$queryst.="  AND cab.id_sucursal  in (" . join(',', @id_sucursal_array)   . ") ";}
		if ($forminput->param('buque') ne "")
			{$queryst.="  AND cab.id_buque = " . $forminput->param('buque');}
		if ($forminput->param('fecha_desde') ne "" and $forminput->param('fecha_hasta') ne ""){
			$queryst.=" and (fecha_emis BETWEEN '".$forminput->param('fecha_desde')."' AND '".$forminput->param('fecha_hasta')."')";
		}elsif ($forminput->param('fecha_desde') ne ""){
			$queryst.=" and fecha_emis >= '".$forminput->param('fecha_desde')."' ";
		}elsif ($forminput->param('fecha_hasta') ne ""){
			$queryst.=" and fecha_emis <= '".$forminput->param('fecha_hasta')."' ";
		}
		$queryst.="UNION ALL
		
				SELECT   6 as id_sucursal,
					mov.COD_CLASIF,
					ict.COD_CLIENT,
					RAZON_SOCI as desc_cliente,
					T_COMP,
					N_COMP,
					case when op.fecha_entrada_real is null then convert(varchar(10), op.fecha_entrada_programada, 105) else convert(varchar(10), op.fecha_entrada_real, 105) end as ETA,
					" . $fechaaux->getSqlServerSelect('FECHA_EMIS', 'FECHA_EMIS') . ",
					COTIZ,
					ESTADO, est.id_estado as ESTADO_OPE,
					cab.id_operacion,
					CASE WHEN t_comp in ('N/C', 'NCI', 'REC') THEN unidades * ( -1) ELSE unidades END as unidades,
					CASE WHEN t_comp in ('N/C', 'NCI', 'REC') THEN importe * ( -1)  ELSE importe END as pesos,
					v.NOMBRE_VEN as vendedor
				FROM INDEP_UY.dbo.GVA12 mov
					join isa.dbo.isa_operaciones_cab cab on cab.nro_ext_operacion COLLATE Modern_Spanish_CI_AI = mov.COD_CLASIF
					join INDEP_UY.dbo.GVA14 ict on ict.COD_CLIENT = mov.COD_CLIENT
					LEFT JOIN isa.dbo.isa_operaciones_puertos op on cab.id_operacion = op.id_operacion and op.parada = 1
					LEFT JOIN INDEP_UY.dbo.GVA23 v ON ( mov.COD_VENDED = v.COD_VENDED )
					LEFT JOIN (select a.id_operacion, a.id_estado from isa.dbo.isa_operaciones_evolucion a
								join (select max (fecha) as fecha, id_operacion from isa.dbo.isa_operaciones_evolucion group by id_operacion)
								b on a.id_operacion = b.id_operacion and a.fecha = b.fecha) est on cab.id_operacion = est.id_operacion				
				WHERE estado in ('PEN',	  'CTA',  'IMP',  'ANU',  'CAN', 'PAG') 
					AND mov.cod_clasif is not null 
					AND mov.cod_clasif != ''";
		
		if ($tiene_cliente)
			{$queryst.=" AND ict.RAZON_SOCI+ict.COD_CLIENT COLLATE Modern_Spanish_CI_AI in (" . join(',', @cod_client)   . ") " ;}	
		if ($forminput->param('nro_ext_operacion') ne "")
			{$queryst.="    AND mov.COD_CLASIF like '" . $forminput->param('nro_ext_operacion') . "' ";}
		if ( $forminput->param('cb_pendientes') eq "Y"){
			$queryst.=" and estado in ('PEN','CTA', 'PAG') " ;
		}
		if ($tiene_estado){
			$queryst.=" and est.id_estado in (" . join(',', @id_estado)   . ") " ;
		}
		
		if ($forminput->param('id_sucursal'))
			{$queryst.="  AND cab.id_sucursal  in (" . join(',', @id_sucursal_array)   . ") ";}	
		if ($forminput->param('buque') ne "")
			{$queryst.="  AND cab.id_buque = " . $forminput->param('buque');}		
		if ($forminput->param('fecha_desde') ne "" and $forminput->param('fecha_hasta') ne ""){
			$queryst.=" and (fecha_emis BETWEEN '".$forminput->param('fecha_desde')."' AND '".$forminput->param('fecha_hasta')."')";
		}elsif ($forminput->param('fecha_desde') ne ""){
			$queryst.=" and fecha_emis >= '".$forminput->param('fecha_desde')."' ";
		}elsif ($forminput->param('fecha_hasta') ne ""){
			$queryst.=" and fecha_emis <= '".$forminput->param('fecha_hasta')."' ";
		}	
		$queryst.="UNION ALL
		
				SELECT   7 as id_sucursal,
					mov.COD_CLASIF,
					ict.COD_CLIENT,
					RAZON_SOCI as desc_cliente,
					T_COMP,
					N_COMP,
					case when op.fecha_entrada_real is null then convert(varchar(10), op.fecha_entrada_programada, 105) else convert(varchar(10), op.fecha_entrada_real, 105) end as ETA,
					" . $fechaaux->getSqlServerSelect('FECHA_EMIS', 'FECHA_EMIS') . ",
					COTIZ,
					ESTADO, est.id_estado as ESTADO_OPE,
					cab.id_operacion,
					CASE WHEN t_comp in ('N/C', 'NCI', 'REC') THEN unidades * ( -1) ELSE unidades END as unidades,
					CASE WHEN t_comp in ('N/C', 'NCI', 'REC') THEN importe * ( -1)  ELSE importe END as pesos,
					v.NOMBRE_VEN as vendedor
				FROM Tsolis.dbo.GVA12 mov
					join isa.dbo.isa_operaciones_cab cab on cab.nro_ext_operacion COLLATE Modern_Spanish_CI_AI = mov.COD_CLASIF
					join Tsolis.dbo.GVA14 ict on ict.COD_CLIENT = mov.COD_CLIENT
					LEFT JOIN isa.dbo.isa_operaciones_puertos op on cab.id_operacion = op.id_operacion and op.parada = 1
					LEFT JOIN Tsolis.dbo.GVA23 v ON ( mov.COD_VENDED = v.COD_VENDED )
					LEFT JOIN (select a.id_operacion, a.id_estado from isa.dbo.isa_operaciones_evolucion a
								join (select max (fecha) as fecha, id_operacion from isa.dbo.isa_operaciones_evolucion group by id_operacion)
								b on a.id_operacion = b.id_operacion and a.fecha = b.fecha) est on cab.id_operacion = est.id_operacion				
				WHERE estado in ('PEN',	  'CTA',  'IMP',  'ANU',  'CAN', 'PAG') 
					AND mov.cod_clasif is not null 
					AND mov.cod_clasif != ''"; 
		if ($tiene_cliente)
			{$queryst.=" AND ict.RAZON_SOCI+ict.COD_CLIENT COLLATE Modern_Spanish_CI_AI in (" . join(',', @cod_client)   . ") " ;}	
		if ($forminput->param('nro_ext_operacion') ne "")
			{$queryst.="    AND mov.COD_CLASIF like '" . $forminput->param('nro_ext_operacion') . "' ";}
		if ( $forminput->param('cb_pendientes') eq "Y"){
			$queryst.=" and estado in ('PEN','CTA', 'PAG') " ;
		}
		if ($tiene_estado){
			$queryst.=" and est.id_estado in (" . join(',', @id_estado)   . ") " ;
		}
		
		if ($forminput->param('id_sucursal'))
			{$queryst.="  AND cab.id_sucursal  in (" . join(',', @id_sucursal_array)   . ") ";}			
		if ($forminput->param('buque') ne "")
			{$queryst.="  AND cab.id_buque = " . $forminput->param('buque');}
		if ($forminput->param('fecha_desde') ne "" and $forminput->param('fecha_hasta') ne ""){
			$queryst.=" and (fecha_emis BETWEEN '".$forminput->param('fecha_desde')."' AND '".$forminput->param('fecha_hasta')."')";
		}elsif ($forminput->param('fecha_desde') ne ""){
			$queryst.=" and fecha_emis >= '".$forminput->param('fecha_desde')."' ";
		}elsif ($forminput->param('fecha_hasta') ne ""){
			$queryst.=" and fecha_emis <= '".$forminput->param('fecha_hasta')."' ";
		}
	
		$queryst.="UNION ALL
		
				SELECT   8 as id_sucursal,
					mov.COD_CLASIF,
					ict.COD_CLIENT,
					RAZON_SOCI as desc_cliente,
					T_COMP,
					N_COMP,
					case when op.fecha_entrada_real is null then convert(varchar(10), op.fecha_entrada_programada, 105) else convert(varchar(10), op.fecha_entrada_real, 105) end as ETA,
					" . $fechaaux->getSqlServerSelect('FECHA_EMIS', 'FECHA_EMIS') . ",
					COTIZ,
					ESTADO, est.id_estado as ESTADO_OPE,
					cab.id_operacion,
					CASE WHEN t_comp in ('N/C', 'NCI', 'REC') THEN unidades * ( -1) ELSE unidades END as unidades,
					CASE WHEN t_comp in ('N/C', 'NCI', 'REC') THEN importe * ( -1)  ELSE importe END as pesos,
					v.NOMBRE_VEN as vendedor
				FROM Tsolis_URU.dbo.GVA12 mov
					join isa.dbo.isa_operaciones_cab cab on cab.nro_ext_operacion COLLATE Modern_Spanish_CI_AI = mov.COD_CLASIF
					join Tsolis_URU.dbo.GVA14 ict on ict.COD_CLIENT = mov.COD_CLIENT
					LEFT JOIN isa.dbo.isa_operaciones_puertos op on cab.id_operacion = op.id_operacion and op.parada = 1
					LEFT JOIN Tsolis_URU.dbo.GVA23 v ON ( mov.COD_VENDED = v.COD_VENDED )
					LEFT JOIN (select a.id_operacion, a.id_estado from isa.dbo.isa_operaciones_evolucion a
								join (select max (fecha) as fecha, id_operacion from isa.dbo.isa_operaciones_evolucion group by id_operacion)
								b on a.id_operacion = b.id_operacion and a.fecha = b.fecha) est on cab.id_operacion = est.id_operacion				
				WHERE estado in ('PEN',	  'CTA',  'IMP',  'ANU',  'CAN', 'PAG') 
					AND mov.cod_clasif is not null
					AND mov.cod_clasif != ''"; 
		if ($tiene_cliente)
			{$queryst.=" AND ict.RAZON_SOCI+ict.COD_CLIENT COLLATE Modern_Spanish_CI_AI in (" . join(',', @cod_client)   . ") " ;}	
		if ($forminput->param('nro_ext_operacion') ne "")
			{$queryst.="    AND mov.COD_CLASIF like '" . $forminput->param('nro_ext_operacion') . "' ";}
		if ( $forminput->param('cb_pendientes') eq "Y"){
			$queryst.=" and estado in ('PEN','CTA', 'PAG') " ;
		}
		if ($tiene_estado){
			$queryst.=" and est.id_estado in (" . join(',', @id_estado)   . ") " ;
		}
		
		if ($forminput->param('id_sucursal'))
			{$queryst.="  AND cab.id_sucursal  in (" . join(',', @id_sucursal_array)   . ") ";}			
		if ($forminput->param('buque') ne "")
			{$queryst.="  AND cab.id_buque = " . $forminput->param('buque');}
		if ($forminput->param('fecha_desde') ne "" and $forminput->param('fecha_hasta') ne ""){
			$queryst.=" and (fecha_emis BETWEEN '".$forminput->param('fecha_desde')."' AND '".$forminput->param('fecha_hasta')."')";
		}elsif ($forminput->param('fecha_desde') ne ""){
			$queryst.=" and fecha_emis >= '".$forminput->param('fecha_desde')."' ";
		}elsif ($forminput->param('fecha_hasta') ne ""){
			$queryst.=" and fecha_emis <= '".$forminput->param('fecha_hasta')."' ";
		}

		$queryst.="UNION ALL
		
				SELECT   10 as id_sucursal,
					mov.COD_CLASIF,
					ict.COD_CLIENT,
					RAZON_SOCI as desc_cliente,
					T_COMP,
					N_COMP,
					case when op.fecha_entrada_real is null then convert(varchar(10), op.fecha_entrada_programada, 105) else convert(varchar(10), op.fecha_entrada_real, 105) end as ETA,
					" . $fechaaux->getSqlServerSelect('FECHA_EMIS', 'FECHA_EMIS') . ",
					COTIZ,
					ESTADO, est.id_estado as ESTADO_OPE,
					cab.id_operacion,
					CASE WHEN t_comp in ('N/C', 'NCI', 'REC') THEN unidades * ( -1) ELSE unidades END as unidades,
					CASE WHEN t_comp in ('N/C', 'NCI', 'REC') THEN importe * ( -1)  ELSE importe END as pesos,
					v.NOMBRE_VEN as vendedor
				FROM Cruising_Ush.dbo.GVA12 mov
					join isa.dbo.isa_operaciones_cab cab on cab.nro_ext_operacion COLLATE Modern_Spanish_CI_AI = mov.COD_CLASIF
					join Cruising_Ush.dbo.GVA14 ict on ict.COD_CLIENT = mov.COD_CLIENT
					LEFT JOIN isa.dbo.isa_operaciones_puertos op on cab.id_operacion = op.id_operacion and op.parada = 1
					LEFT JOIN Cruising_Ush.dbo.GVA23 v ON ( mov.COD_VENDED = v.COD_VENDED )
					LEFT JOIN (select a.id_operacion, a.id_estado from isa.dbo.isa_operaciones_evolucion a
								join (select max (fecha) as fecha, id_operacion from isa.dbo.isa_operaciones_evolucion group by id_operacion)
								b on a.id_operacion = b.id_operacion and a.fecha = b.fecha) est on cab.id_operacion = est.id_operacion				
				WHERE estado in ('PEN',	  'CTA',  'IMP',  'ANU',  'CAN', 'PAG') 
					AND mov.cod_clasif is not null
					AND mov.cod_clasif != ''"; 
		if ($tiene_cliente)
			{$queryst.=" AND ict.RAZON_SOCI+ict.COD_CLIENT COLLATE Modern_Spanish_CI_AI in (" . join(',', @cod_client)   . ") " ;}	
		if ($forminput->param('nro_ext_operacion') ne "")
			{$queryst.="    AND mov.COD_CLASIF like '" . $forminput->param('nro_ext_operacion') . "' ";}
		if ( $forminput->param('cb_pendientes') eq "Y"){
			$queryst.=" and estado in ('PEN','CTA', 'PAG') " ;
		}
		if ($tiene_estado){
			$queryst.=" and est.id_estado in (" . join(',', @id_estado)   . ") " ;
		}
		
		if ($forminput->param('id_sucursal'))
			{$queryst.="  AND cab.id_sucursal  in (" . join(',', @id_sucursal_array)   . ") ";}			
		if ($forminput->param('buque') ne "")
			{$queryst.="  AND cab.id_buque = " . $forminput->param('buque');}
		if ($forminput->param('fecha_desde') ne "" and $forminput->param('fecha_hasta') ne ""){
			$queryst.=" and (fecha_emis BETWEEN '".$forminput->param('fecha_desde')."' AND '".$forminput->param('fecha_hasta')."')";
		}elsif ($forminput->param('fecha_desde') ne ""){
			$queryst.=" and fecha_emis >= '".$forminput->param('fecha_desde')."' ";
		}elsif ($forminput->param('fecha_hasta') ne ""){
			$queryst.=" and fecha_emis <= '".$forminput->param('fecha_hasta')."' ";
		}
		
		$queryst.="order by mov.cod_clasif,  cod_client, RAZON_SOCI ";
	}

    $Std::Config::debugging_digikol->ShowOnDebug('Query Mov : ' . $queryst . '  <br>');                             
    my $query		= Std::Query->new($conexionbd->conexion());
    $query->querymultiple($queryst);
    my $arreglomovxope	= $query->getfilas();		   
    my $cantmovxope		= $query->getcantfilas();	
	
	my $numero          = "";
	my $total_gen_dol_x_ope	= 0;
	my $total_gen_pes_x_ope	= 0;
	my $content_nro_ope = "";
	my $content_nro_ope_real = "";
	my $content_buque 	= "";
	my $content_eta 	= "";
	my $content_cliente = "";
	my $content_vendedor = "";
	my $content_dolares = 0;
	my $content_pesos	= 0;
	my $estado			= "";
	my $estado_ope		= "";
	my $content_fecha	= "";
	my $content_cotiz	= "";
	my $content_cbte	= "";
	my $curr_rec		= 0; 
	my $x_movs			= 0; 
	my $content_acciones = "";
	my $x_movimientos	= 0; 
	my $x_ope_excel	= 0; 
	my $arreglo_listado	;
    my $clienteant="";
	my $sucursal_aux;
	my $imp_dol_x_cli 	= 0;
	my $imp_pes_x_cli	= 0;
	my $imprimo_subtotal	= 0;
	my $total_dol_x_ope 	= 0; 
	my $total_pes_x_ope		= 0; 
	
	my $cliente_anterior;
	my $muestra_subtotal;
	my $ope_anterior;
	my $content_tcomp	= "";

	my $cliente_filtro ;
	   
	$Std::Config::debugging_digikol->ShowOnDebug('Cantidad de operaciones : ' . $cantmovxope . '  <br>');    
	my $operacionaux	= '';
	my $operacionaux	= '';

	##Recorro los registros devueltos por la consulta
	for ($x_movs=0; $x_movs<$cantmovxope; )
	{
		my $content_depto = "-";

		##Pongo el botón de acciones, nro de ope y buque sólo para el primer registro de cada operacion
		if ($content_nro_ope_real eq $arreglomovxope->[$x_movs]{'COD_CLASIF'} and $x_movs > 0){
			$content_nro_ope	= '';	
			$content_acciones 	= '';
			$content_buque 		= '';
			$content_eta 		= '';
			$content_cliente  	= '';

		}else{
			$operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $arreglomovxope->[$x_movs]{'id_operacion'});

			my $buqueaux	 = Ope::Buque->new($conexionbd->conexion(), $operacionaux->getProperty('id_buque'));
			
			$content_nro_ope	= $arreglomovxope->[$x_movs]{'COD_CLASIF'};	
			$content_acciones 	= $operacionaux->getBotonera();
			$content_buque 		= $buqueaux->getProperty('nombre');
			$content_eta 		= $arreglomovxope->[$x_movs]{'ETA'};	
			$sucursal_aux		= Ope::Sucursal->new($conexionbd->conexion(), 
									$arreglomovxope->[$x_movs]{'id_sucursal'});
			$content_cliente  	= $sucursal_aux->getProperty('nombre_sucursal') . 
											"  -  "  . $arreglomovxope->[$x_movs]{'desc_cliente'} . ' (' . $arreglomovxope->[$x_movs]{'COD_CLIENT'} . ')' ;

		}
		
		$content_nro_ope_real	= $arreglomovxope->[$x_movs]{'COD_CLASIF'};	
		
		$content_tcomp		= $arreglomovxope->[$x_movs]{'T_COMP'};

		if ( ($content_tcomp eq 'REC' ) ) {
			$content_tcomp = 'ADV';
		} elsif ($content_tcomp eq 'N/C' ) {
		
			my $query_dep_nc ="select top 1 n_comp from ".$sucursal_aux->getProperty('dblink')."historial_cuentas_corrientes where ID_GVA12_CAN in (
			select id_gva12 from ".$sucursal_aux->getProperty('dblink')."gva12 where t_comp in ('N/C') and cod_client = '".$arreglomovxope->[$x_movs]{'COD_CLIENT'}."' 
			and n_comp = '".$arreglomovxope->[$x_movs]{'N_COMP'}."'
			) and t_comp_can in ('N/C') and OPERACION = 'A' and T_COMP = 'FAC'
			order by FECHA"; 
			
			##if ($usuario->getProperty('id_usuario') eq 'lsalvoni')
			##{
			##	
			##	print $query_dep_nc;
			##}
    		my $query_rec_dep_nc =  $query->queryrecord($query_dep_nc);	   
			my $n_comp_ref = $query_rec_dep_nc->{'n_comp'};

			##		print "-.-".$n_comp_ref;
			if ($n_comp_ref and ( ($arreglomovxope->[$x_movs]{'id_sucursal'} eq 7 or $arreglomovxope->[$x_movs]{'id_sucursal'} eq 8  or $arreglomovxope->[$x_movs]{'id_sucursal'} eq 10)))
			{
				my $ped = Tango::PED->new($conexionbd->conexion());
				
				##my $nro_pedido =  $ped->getPEDfromFac($arreglomovxope->[$x_movs]{'id_sucursal'}, $n_comp_ref);
				( my $nro_pedido, my $id_preliquidacion ) = $ped->getPedLiqbyFac($arreglomovxope->[$x_movs]{'id_sucursal'}, $n_comp_ref, $arreglomovxope->[$x_movs]{'COD_CLIENT'});
			
			
				if ( $nro_pedido ) 
				{
						$ped->getProperty('id_sucursal', $arreglomovxope->[$x_movs]{'id_sucursal'});
						$ped->getProperty('NRO_PEDIDO', $nro_pedido);
						$ped->getDatosPED($arreglomovxope->[$x_movs]{'id_sucursal'}, $nro_pedido);
						$content_depto = $ped->getProperty('LEYENDA_4');
						if (!$content_depto)
						{
							my $preliqaux = Tango::Preliquidacion->new($conexionbd->conexion(), $id_preliquidacion);
							if ( $preliqaux->getProperty('id_plancuentas'))
							{
								my $plancuentauax = Ope::PlanCuenta->new($conexionbd->conexion());
								$plancuentauax->setProperty('id_plancuentas', $preliqaux->getProperty('id_plancuentas'));
								$content_depto = $plancuentauax->getNombreDeptoPlanCuentas( $preliqaux->getProperty('id_depto_cli'));
							}	
						}	
				}
				
				# my $preliqaux = Tango::Preliquidacion->new($conexionbd->conexion(), 
						# $id_preliquidacion);
				# if ( ($preliqaux->getProperty('id_sucursal') eq 7 or $preliqaux->getProperty('id_sucursal') eq 8  or $preliqaux->getProperty('id_sucursal') eq 10) and $preliqaux->getProperty('id_plancuentas'))
				# {
					
					# my $plancuentauax = Ope::PlanCuenta->new($conexionbd->conexion());
					# $plancuentauax->setProperty('id_plancuentas', $preliqaux->getProperty('id_plancuentas'));
					# $content_depto = $plancuentauax->getNombreDeptoPlanCuentas( $preliqaux->getProperty('id_depto_cli'));
				# }
			}
		
			$content_tcomp = 'C/N';
		} elsif 	($content_tcomp eq 'FAC' ) {
			$content_tcomp = 'INV';
		}
		
		$listado_html .= "<tr>\n";   
		my $desc_cliente="";
        # ---------------------------------------------------------
		# SI CAMBIO DE CLIENTE ARMO EL ENCABEZADO
		# --------------------------------------------------------
		if ($arreglomovxope->[$x_movs]{'id_sucursal'} . "-" .  
											$arreglomovxope->[$x_movs]{'COD_CLIENT'} ne $clienteant)
		{
			


			$clienteant    			= $arreglomovxope->[$x_movs]{'id_sucursal'} . "-" .  
										$arreglomovxope->[$x_movs]{'COD_CLIENT'};
			$sucursal_aux			= Ope::Sucursal->new($conexionbd->conexion(), 
										$arreglomovxope->[$x_movs]{'id_sucursal'});
			$content_cliente  		= $sucursal_aux->getProperty('nombre_sucursal') . 
											"  -  "  . $arreglomovxope->[$x_movs]{'desc_cliente'} . ' (' . $arreglomovxope->[$x_movs]{'COD_CLIENT'} . ')' ;
		}
		
		
		my $nro_comp = $arreglomovxope->[$x_movs]{'N_COMP'};
		
		if ($arreglomovxope->[$x_movs]{'id_sucursal'} eq '8' or $arreglomovxope->[$x_movs]{'id_sucursal'} eq '6' or $arreglomovxope->[$x_movs]{'id_sucursal'} eq '3' ){
		
			my $letra = substr($nro_comp, 0, 1); 
			
			$nro_comp = substr($nro_comp, 6);
			
			$letra =~ s/E/A/g; 
			
			$nro_comp = $letra.$nro_comp;
		}
		
		$content_cbte			= $content_tcomp . "." . $nro_comp;
		$content_fecha			= $arreglomovxope->[$x_movs]{'FECHA_EMIS'} ;
		$content_cotiz			= $arreglomovxope->[$x_movs]{'COTIZ'} ;
		$content_dolares		= $arreglomovxope->[$x_movs]{'unidades'};
		$content_pesos			= $arreglomovxope->[$x_movs]{'pesos'};
		$content_vendedor		= $arreglomovxope->[$x_movs]{'vendedor'};
		$estado_ope = $operacionaux->getDescEstadoOperacion($arreglomovxope->[$x_movs]{'ESTADO_OPE'});

		##Según si hay cliente o no muestro el estado en ingles o español
		if ( $forminput->param('cliente') ne ""  and $forminput->param('cliente') ne "0"){
			$estado	= getDescEstadoComprobanteIngles($arreglomovxope->[$x_movs]{'ESTADO'});
		}else{
			$estado	= getDescEstadoComprobante($arreglomovxope->[$x_movs]{'ESTADO'});
		}
		
		
		my $id_preliquidacion;
		my $nro_pedido;
		
		$Std::Config::debugging_digikol->ShowOnDebug('<br>---------------------------------------------------------------------<br>Id SUCURSAL de la factura  : ' . $arreglomovxope->[$x_movs]{'id_sucursal'} . '  <br>');  
		$Std::Config::debugging_digikol->ShowOnDebug('<br>---------------------------------------------------------------------<br>FACTURA  : ' . $arreglomovxope->[$x_movs]{'N_COMP'} . '  <br>');  
		if ( ($arreglomovxope->[$x_movs]{'id_sucursal'} eq 7 or $arreglomovxope->[$x_movs]{'id_sucursal'} eq 8  
				or $arreglomovxope->[$x_movs]{'id_sucursal'} eq 10 ) and $arreglomovxope->[$x_movs]{'T_COMP'} eq "FAC" 
				and $content_cliente ne "SubTotal")
		{
		
			my $ped = Tango::PED->new($conexionbd->conexion());
			$Std::Config::debugging_digikol->ShowOnDebug('<br>---------<br>Entro x suc de navis  : ' . $arreglomovxope->[$x_movs]{'id_sucursal'} . '  <br>');  

			## $nro_pedido =  $ped->getPEDfromFac($arreglomovxope->[$x_movs]{'id_sucursal'}, $arreglomovxope->[$x_movs]{'N_COMP'});
			( $nro_pedido, $id_preliquidacion ) = $ped->getPedLiqbyFac($arreglomovxope->[$x_movs]{'id_sucursal'}, $arreglomovxope->[$x_movs]{'N_COMP'}, $arreglomovxope->[$x_movs]{'COD_CLIENT'});		
			$Std::Config::debugging_digikol->ShowOnDebug('<br> peodido : ' .  $nro_pedido . 'liquidacion : ' .$id_preliquidacion );
			if ( $nro_pedido ) 
			{
				$ped->getProperty('id_sucursal', $arreglomovxope->[$x_movs]{'id_sucursal'});
				$ped->getProperty('NRO_PEDIDO', $nro_pedido);
				$ped->getDatosPED($arreglomovxope->[$x_movs]{'id_sucursal'}, $nro_pedido);
				$content_depto = $ped->getProperty('LEYENDA_4');
				if (!$content_depto)
				{ 
					$Std::Config::debugging_digikol->ShowOnDebug('<br>--PRELIQUIDACION LISTMOV: ' . $id_preliquidacion);
					my $preliqaux = Tango::Preliquidacion->new($conexionbd->conexion(), $id_preliquidacion);
					if ( $preliqaux->getProperty('id_plancuentas'))
					{
						my $plancuentauax = Ope::PlanCuenta->new($conexionbd->conexion());
						$plancuentauax->setProperty('id_plancuentas', $preliqaux->getProperty('id_plancuentas'));
						$content_depto = $plancuentauax->getNombreDeptoPlanCuentas( $preliqaux->getProperty('id_depto_cli'));
						$Std::Config::debugging_digikol->ShowOnDebug('<br>--PRELIQUIDACION DEPTO: ' . $content_depto);
					}	
				}
			}
		}	
		# if ( ($arreglomovxope->[$x_movs]{'id_sucursal'} eq 7 or $arreglomovxope->[$x_movs]{'id_sucursal'} eq 8  or $arreglomovxope->[$x_movs]{'id_sucursal'} eq 10 ) and $arreglomovxope->[$x_movs]{'T_COMP'} eq "FAC" and $content_cliente ne "SubTotal"){
		
			# my $ped = Tango::PED->new($conexionbd->conexion());
		
			# ( $nro_pedido, $id_preliquidacion ) = $ped->getPedLiqbyFac($arreglomovxope->[$x_movs]{'id_sucursal'}, $arreglomovxope->[$x_movs]{'N_COMP'}, $arreglomovxope->[$x_movs]{'COD_CLIENT'});
		
			
			# my $preliqaux = Tango::Preliquidacion->new($conexionbd->conexion(), 
					# $id_preliquidacion);
			# if ( ($preliqaux->getProperty('id_sucursal') eq 7 or $preliqaux->getProperty('id_sucursal') eq 8 or $preliqaux->getProperty('id_sucursal') eq 10) and $preliqaux->getProperty('id_plancuentas'))
			# {
				
				# my $plancuentauax = Ope::PlanCuenta->new($conexionbd->conexion());
				# $plancuentauax->setProperty('id_plancuentas', $preliqaux->getProperty('id_plancuentas'));
				# $content_depto = $plancuentauax->getNombreDeptoPlanCuentas( $preliqaux->getProperty('id_depto_cli'));
			# }
		# }
		
		$listado_html .= imprimoDetalleMovimientos ( 
								  $x_movs 
								, $x_movs 
								, $content_nro_ope 
								, $content_buque
								, $content_eta
								, $content_cliente
								, $content_cbte
								, $content_fecha
								, $content_cotiz
								, $content_dolares	
								, $content_pesos
								, $content_vendedor
								, $estado
								, $estado_ope
								, $content_acciones
								, $forminput->param('salida')
								,$sep_campo
								, $sep_registro
								, $content_depto
								); 

		# Agrego Datos al Arreglo

		if ( $forminput->param('salida') eq 'EX') {
			$arreglo_listado->[$x_ope_excel]{'nro_ext_operacion'}	= $content_nro_ope;
			$arreglo_listado->[$x_ope_excel]{'buque'} 			= $content_buque;
			$arreglo_listado->[$x_ope_excel]{'eta'} 			= $content_eta;
			$arreglo_listado->[$x_ope_excel]{'cliente'}			= $content_cliente;
			$arreglo_listado->[$x_ope_excel]{'comprobante'}		= $content_cbte;
			$arreglo_listado->[$x_ope_excel]{'fecha_emis'}		= $content_fecha;
			$arreglo_listado->[$x_ope_excel]{'cotiz'}			= $content_cotiz;
			$arreglo_listado->[$x_ope_excel]{'content_dolares'}	= $content_dolares;
			$arreglo_listado->[$x_ope_excel]{'amount'}			= $content_dolares;
			$arreglo_listado->[$x_ope_excel]{'content_pesos'}	= $content_pesos;
			$arreglo_listado->[$x_ope_excel]{'content_vendedor'}= $content_vendedor;
			$arreglo_listado->[$x_ope_excel]{'estado'}			= $estado;
			$arreglo_listado->[$x_ope_excel]{'estado_ope'}		= $estado_ope;
			$arreglo_listado->[$x_ope_excel]{'departamento'}	= $content_depto;
			
			$x_ope_excel++;
			
		}
		
		$cliente_anterior = $arreglomovxope->[$x_movs]{'COD_CLIENT'};				
		$ope_anterior = $arreglomovxope->[$x_movs]{'COD_CLASIF'};					# Imprimo linea de totales

		if ($content_cliente ne "SubTotal") {
			$imp_dol_x_cli 		 = $imp_dol_x_cli + $arreglomovxope->[$x_movs]{'unidades'};
			$imp_pes_x_cli 		 = $imp_pes_x_cli + $arreglomovxope->[$x_movs]{'pesos'};
			$total_dol_x_ope	 = $total_dol_x_ope + $arreglomovxope->[$x_movs]{'unidades'};
			$total_pes_x_ope 	 = $total_pes_x_ope + $arreglomovxope->[$x_movs]{'pesos'};
			$total_gen_dol_x_ope = $total_gen_dol_x_ope + $arreglomovxope->[$x_movs]{'unidades'};
			$total_gen_pes_x_ope = $total_gen_pes_x_ope + $arreglomovxope->[$x_movs]{'pesos'};
			$x_movs++;
		}
		
		$content_acciones 	= "";
		$content_nro_ope	= "";
		$content_buque 		= "";
		$content_eta 		= "";
		$estado				= "";
		$estado_ope			= "";
		
		
		
		if (($cliente_anterior ne $arreglomovxope->[$x_movs]{'COD_CLIENT'} or $ope_anterior ne $arreglomovxope->[$x_movs]{'COD_CLASIF'})  and $cliente_anterior ne ''){
		
			$content_nro_ope		= "";
			$content_cliente  		= "SubTotal";
			$content_buque 			= "";
			$content_eta 			= "";
			$content_cbte			= "";
			$content_fecha			= "";
			$content_cotiz			= "";
			$content_dolares		= $imp_dol_x_cli;
			$content_pesos			= $imp_pes_x_cli;
			$content_vendedor		= "";
			$estado					= "";
			$estado_ope 			= $operacionaux->getDescEstadoOperacion($arreglomovxope->[$x_movs-1]{'ESTADO_OPE'});
			$content_depto 			= "";
			
			if ( $forminput->param('salida') eq 'EX' and ($tiene_cliente eq "") ) {
				$arreglo_listado->[$x_ope_excel]{'buque'} 			= "";
				$arreglo_listado->[$x_ope_excel]{'eta'} 			= "";
				##$arreglo_listado->[$x_ope_excel]{'cliente'}			= $content_cliente;
				$arreglo_listado->[$x_ope_excel]{'comprobante'}		= "";
				$arreglo_listado->[$x_ope_excel]{'fecha_emis'}		= "";
				$arreglo_listado->[$x_ope_excel]{'cotiz'}			= "";
				$arreglo_listado->[$x_ope_excel]{'content_dolares'}	= $content_dolares;
				$arreglo_listado->[$x_ope_excel]{'content_pesos'}	= $content_pesos;
				$arreglo_listado->[$x_ope_excel]{'content_vendedor'}= "";
				$arreglo_listado->[$x_ope_excel]{'estado'}			= "";
				$arreglo_listado->[$x_ope_excel]{'estado_ope'}		= "";
				$arreglo_listado->[$x_ope_excel]{'departamento'}	= "";
				$x_ope_excel++;
				
			}	
			
			$listado_html .= "<tr>\n";				
			$listado_html .= imprimoDetalleMovimientos ( 
									$x_movs 
									, $x_movs 
									, $content_nro_ope 
									, $content_buque
									, $content_eta
									, $content_cliente
									, $content_cbte
									, $content_fecha
									, $content_cotiz
									, $content_dolares	
									, $content_pesos
									, $content_vendedor
									, $estado
									, $estado_ope
									, $content_acciones
									, $forminput->param('salida')
									,$sep_campo
									, $sep_registro
									, $content_depto
									); 
					
			
			
			$imp_dol_x_cli = 0;
			$imp_pes_x_cli = 0;
		}
	

		if ($ope_anterior ne $arreglomovxope->[$x_movs]{'COD_CLASIF'} and $ope_anterior ne ''){
								# Imprimo linea de totales
			$content_nro_ope		= "Total";
			$content_cliente  		= "";
			$content_buque 			= "";
			$content_eta 			= "";
			$content_cbte			= "";
			$content_fecha			= "";
			$content_cotiz			= "";
			$content_dolares		= $total_dol_x_ope;
			$content_pesos			= $total_pes_x_ope;
			$content_vendedor		= "";
			$estado					= "";
			$estado_ope				= "";
			$content_depto 			= "";
	
		
			# Mando saldo por mail de todas las operaciones seleccionadas.
			if ( $forminput->param('cb_saldo') eq 'Y' )
			{
				$opelistaux	= Ope::OpeListado->new($conexionbd->conexion(), $arreglomovxope->[$x_movs]{'id_operacion'}, 'Y');
				$opelistaux->ArmoArchivos();
			}	
			$listado_html .= "<tr>\n";				
			$listado_html .= imprimoDetalleMovimientos ( 
									$x_movs 
									, $x_movs 
									, $content_nro_ope 
									, $content_buque
									, $content_eta
									, $content_cliente
									, $content_cbte
									, $content_fecha
									, $content_cotiz
									, $content_dolares	
									, $content_pesos	
									, $content_vendedor	
									, $estado	
									, $estado_ope	
									, $content_acciones
									, $forminput->param('salida')
									, $sep_campo
									, $sep_registro
									, $content_depto
									); 
			
			if ( $forminput->param('salida') eq 'EX') {
				$arreglo_listado->[$x_ope_excel]{'buque'} 			= "Total";
				$arreglo_listado->[$x_ope_excel]{'eta'} 			= $content_eta;
				$arreglo_listado->[$x_ope_excel]{'cliente'}			= $content_cliente;
				$arreglo_listado->[$x_ope_excel]{'comprobante'}		= $content_cbte;
				$arreglo_listado->[$x_ope_excel]{'fecha_emis'}		= $content_fecha;
				$arreglo_listado->[$x_ope_excel]{'cotiz'}			= $content_cotiz;
				$arreglo_listado->[$x_ope_excel]{'content_dolares'}	= $content_dolares;
				$arreglo_listado->[$x_ope_excel]{'content_pesos'}	= $content_pesos;
				$arreglo_listado->[$x_ope_excel]{'content_vendedor'}= $content_vendedor;
				$arreglo_listado->[$x_ope_excel]{'estado'}			= $estado;
				$arreglo_listado->[$x_ope_excel]{'estado_ope'}		= $estado_ope;
				$arreglo_listado->[$x_ope_excel]{'amount'}			= $content_dolares;
				$arreglo_listado->[$x_ope_excel]{'departamento'}	= $content_depto;
				$x_ope_excel++;
				
			}	
		
			$total_dol_x_ope = 0;
			$total_pes_x_ope = 0;
	
		}
	

		
	} ## Fin del ciclo de los comprobantes por operacion 

	# Subtotal Para el Ultimo Cliente de la Ultima Operacion
	if ( $forminput->param('salida') eq 'EX'){

	 		##$Std::Config::debugging_digikol->ShowOnDebug('Total x cliente: ' . $total_gen_dol_x_ope. '  <br>');
			##$Std::Config::debugging_digikol->ShowOnDebug('indice: ' . $x_ope_excel. '  <br>');
			$arreglo_listado->[$x_ope_excel]{'nro_ext_operacion'}	= "";
			$arreglo_listado->[$x_ope_excel]{'buque'} 			= "Total General";
			$arreglo_listado->[$x_ope_excel]{'eta'} 			= "";
			$arreglo_listado->[$x_ope_excel]{'cliente'}			= "";
			$arreglo_listado->[$x_ope_excel]{'comprobante'}		= "";
			$arreglo_listado->[$x_ope_excel]{'fecha_emis'}		= "";
			$arreglo_listado->[$x_ope_excel]{'cotiz'}			= "";
			$arreglo_listado->[$x_ope_excel]{'content_dolares'}	= $total_gen_dol_x_ope;
			$arreglo_listado->[$x_ope_excel]{'content_pesos'}	= $total_gen_pes_x_ope;
			$arreglo_listado->[$x_ope_excel]{'amount'}			= $total_gen_dol_x_ope;
			$arreglo_listado->[$x_ope_excel]{'content_vendedor'}= "";
			$arreglo_listado->[$x_ope_excel]{'estado'}			= $estado;
			$arreglo_listado->[$x_ope_excel]{'estado_ope'}		= $estado_ope;
			$arreglo_listado->[$x_ope_excel]{'departamento'}	= "-";
			
			##A pedido de Tomas bergada muestro siempre la vista de cliente
			##if ( $forminput->param('cliente') ne ""  and $forminput->param('cliente') ne "0"){
			##	$listado_html = imprimoListadoMovimientosExcelxCliente($arreglo_listado, $x_ope_excel);
			##}else{
			##	$listado_html = imprimoListadoMovimientosExcel($arreglo_listado, $x_ope_excel);
			##}

			$listado_html = imprimoListadoMovimientosExcelxCliente($arreglo_listado, $x_ope_excel, $forminput->param('id_sucursal'));
			
	}else{   

		
		if ($cantmovxope == 0)
		{
			$listado_html = "No hay Operaciones.";
		} else
		{ 	
			$listado_html .= "<tr>\n";

    		#==== Pie de la Columna Nro
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_nro');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','Total General');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            #==== Pie de la Columna Buque
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_buque');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
 
            #==== Pie de la Columna ETA
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_eta');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
			
    		#==== Pie de la Columna Cliente
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_cliente');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            #==== Pie de la Columna Comprobante
    		
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_comprobante');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    		       
            #==== Pie de la Columna Fecha
    		
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_fecha');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
			
			 #==== Pie de la Columna Fecha
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_cotiz');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
			my $content_money ="";
			my $numero = Std::Numero->new($total_gen_dol_x_ope);
			$content_money =$numero->FormatoNumero('MONEDA');
            #==== Pie de la Columna Dolares
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_dolares');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content',$content_money);
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
			
			my $numero = Std::Numero->new($total_gen_pes_x_ope);
			$content_money =$numero->FormatoNumero('MONEDA');
            
			#==== Pie de la Columna Pesos
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_pesos');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content',$content_money);
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();			
			
			  
			#==== Pie de la Columna Vendedor
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_vendedor');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();	

			#==== Pie de la Columna estado
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','estado');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content',$estado);
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos); 
    		$listado_html.=$tag->gethtml();		

			#==== Pie de la Columna estado
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','estado_ope');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content',$estado);
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos); 
    		$listado_html.=$tag->gethtml();		
			
			#==== Pie de la Columna depto
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','depto');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content',$estado);
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos); 
    		$listado_html.=$tag->gethtml();		
			
    		#==== Detalle de la Columna Acciones
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_acciones');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
    	   $listado_html .= "</tr>\n";
    	 }	
    	 $listado_html .= "</table>\n";		
    	} 
		return $listado_html;
}

sub ArmoComboEstados {
	my $estado		= shift;
	my $rec_selected 	= shift;
	
	#if (!$rec_selected)
	#	{$rec_selected = "OC";}
		
	my $combotipo= Std::ComboOpciones->new($estado,$rec_selected,'',1);
	
	my $operacionaux	= Ope::Operacion->new($conexionbd->conexion());

	$combotipo->addopcion('','');
	$combotipo->addopcion('BO',$operacionaux->getDescEstadoOperacion('BO'));
	$combotipo->addopcion('PR',$operacionaux->getDescEstadoOperacion('PR'));
	$combotipo->addopcion('NO',$operacionaux->getDescEstadoOperacion('NO'));
	$combotipo->addopcion('OC',$operacionaux->getDescEstadoOperacion('OC'));
	$combotipo->addopcion('DE',$operacionaux->getDescEstadoOperacion('DE'));
	$combotipo->addopcion('SB',$operacionaux->getDescEstadoOperacion('SB'));
	$combotipo->addopcion('CU',$operacionaux->getDescEstadoOperacion('CU'));
	$combotipo->addopcion('CE',$operacionaux->getDescEstadoOperacion('CE'));
	
	return $combotipo;
}

sub armocombosalida{
	my $salida     	= shift;
	my $salida_selected 	= shift;
	
	if (!$salida_selected)
		{$salida_selected = "PT";}
		
	my $combosalida= Std::ComboOpciones->new($salida,$salida_selected);
	
	$combosalida->addopcion('PT'  ,'PANTALLA');
	$combosalida->addopcion('EX'  ,'EXCEL');
	
	return $combosalida;
}


sub armoJavaScript{

	my $txt_java="";

	$txt_java .= "<SCRIPT>\n";
	$txt_java .= "  <!--\n";
	$txt_java .= "    function hideDate(x){\n";
#	$txt_java .= "      alert(x)\n";
	$txt_java .= "      if (x == 'BLIQ'){\n";
#	$txt_java .= "         alert('iguales a BLIQ')\n";
#	Fecha desde 
#	$txt_java .= "        var fecha_desde=document.lismovs.fecha_desde\n";
#	$txt_java .= "        var newObject = document.createElement('input');\n";
#	$txt_java .= "                           newObject.type = 'text';\n";
#	$txt_java .= "        if(fecha_desde.size)      newObject.size = fecha_desde.size;\n";
#	$txt_java .= "        if(fecha_desde.value)     newObject.value = fecha_desde.value;\n";
#	$txt_java .= "        if(fecha_desde.name)      newObject.name = fecha_desde.name;\n";
#	$txt_java .= "        if(fecha_desde.maxlength) newObject.maxlength = fecha_desde.maxlength;\n";
#	$txt_java .= "        if(fecha_desde.onKeyUp)   newObject.onKeyUp = fecha_desde.onKeyUp;\n";
#	$txt_java .= "        if(fecha_desde.id)        newObject.id = fecha_desde.id;\n";
#	$txt_java .= "        if(fecha_desde.className) newObject.className = fecha_desde.className;\n";
#	$txt_java .= "        fecha_desde.parentNode.replaceChild(newObject,fecha_desde);\n";

#	Fecha desde
	$txt_java .= "        fecha_desde=document.lismovs.fecha_desde\n";
	$txt_java .= "        fecha_desde.removeAttribute('disabled'); \n";
#	Fecha hasta
	$txt_java .= "        fecha_desde=document.lismovs.fecha_hasta\n";
	$txt_java .= "        fecha_desde.removeAttribute('disabled'); \n";

#	$txt_java .= "        return newObject;\n";
#	Fecha hasta
	$txt_java .= "      } else {\n";
#	Fecha desde
	$txt_java .= "        fecha_desde=document.lismovs.fecha_desde\n";
	$txt_java .= "        fecha_desde.setAttribute('disabled', 'disabled'); \n";
	$txt_java .= "        fecha_desde.setAttribute('value', ''); \n";
#	Fecha hasta
	$txt_java .= "        fecha_desde=document.lismovs.fecha_hasta\n";
	$txt_java .= "        fecha_desde.setAttribute('disabled', 'disabled'); \n";
	$txt_java .= "        fecha_desde.setAttribute('value', ''); \n";

	$txt_java .= "      }\n";
	$txt_java .= "    }\n";
	$txt_java .= "  //-->\n";
	$txt_java .= "</SCRIPT> \n";	
	
	return $txt_java;

}

sub armoEncabezadoTablaMovimientos() {
    
    my $listado_html   		= shift;
	my $tipo_lis_movimiento = shift;
    	
    #==== Header de la Columna Nro. Operacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_ext_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Nro. Operacion');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Buque
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_buque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Buque');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
	#==== Header de la Columna ETA
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_eta');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Eta');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Cliente
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cliente');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Cliente');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();


	#==== Header de la Columna Comprobante
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_comprobante');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Comprobante');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();


	#==== Header de la Columna Fecha Emisión
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha.Emisión');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Fecha Emisión
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cotiz');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Cotización');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Fecha Dolares
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_dolares');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Importe.en.Dolares');
	my $atributos=undef;            
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	

	#==== Header de la Columna Fecha Pesos
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_pesos');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Importe.en.Pesos');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Vendedor
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_vendedor');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Vendedor');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Departamento
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_departamento');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Departamento');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();	
	
	#==== Header de la Columna Estado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_estado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Estado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();		

	#==== Header de la Columna Estado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_estado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Estado Ope');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();			
	
	#==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

    return $listado_html;
    
}

sub getDescEstadoComprobante {
	my $estado = shift;

	my $desc_estado = "Estado Desconocido";

	if    ( $estado eq 'PEN' ) { $desc_estado = "Pendiente"; }
	elsif ( $estado eq 'CTA' ) { $desc_estado = "A cuenta"; }
	elsif ( $estado eq 'IMP' ) { $desc_estado = "Imputado"; }
	elsif ( $estado eq 'ANU' ) { $desc_estado = "Anulado"; }
	elsif ( $estado eq 'CAN' ) { $desc_estado = "Cancelado"; }
	elsif ( $estado eq 'PAG' ) { $desc_estado = "Pagado"; }
	
	return $desc_estado;
}

sub imprimoDetalleMovimientos () {
		my $x_movs = shift; 
		my $x_operaciones = shift; 
		my $content_nro_ope = shift ;
		my $content_buque 	= shift; 
		my $content_eta	 	= shift; 
		my $content_cliente	= shift; 
		my $content_cbte	= shift;  #$arreglomovxope->[$x_movs]{'T_COMP'} . " - " . $arreglomovxope->[$x_movs]{'N_COMP'}
		my $content_fecha	= shift;  # $content_fecha $arreglomovxope->[$x_movs]{'fecha_emis'} 
		my $content_cotiz	= shift;
		my $content_dolares	= shift; 
		my $content_pesos	= shift;
		my $content_vendedor= shift;
		my $estado			= shift;
		my $estado_ope		= shift;
		my $content_acciones = shift; 
		my $tipo_salida		= shift;
		my $sep_campo		= shift;
		my $sep_registro	= shift;
		my $content_depto	= shift;
		
		my $listado_html = ""; 
		my $numero		 = "";
		my $estiloCelda	= $Std::Theme::EstiloCeldaTexto;
		my $estiloCeldaResaltado = $Std::Theme::EstiloCeldaTextoResaltado;
		my $estiloCeldaNumero		= $Std::Theme::EstiloCeldaNumero;
		
		if ( $content_nro_ope eq "Total"){
			$estiloCelda 			= $Std::Theme::EstiloCeldaTotalTexto;
			$estiloCeldaResaltado 	= $Std::Theme::EstiloCeldaTotalTexto;
			$estiloCeldaNumero		= $Std::Theme::EstiloCeldaTotalNumero;
		}
		
		if ( $tipo_salida eq 'PT'
			|| $tipo_salida eq 'MA' ) {
					#==== Detalle de la Columna Operacion
    				my $tag = Std::HTMLObject->new();	
    				$tag->setproperty('tipo','celda');
    				$tag->setproperty('name','nro_' . $x_operaciones);
    				$tag->setproperty('clasecss',$estiloCeldaResaltado);
    				$tag->setproperty('content', $content_nro_ope );
    				my $atributos=undef;
    				$tag->setproperty('atributos',$atributos);
    				$listado_html.=$tag->gethtml();
    
    				#==== Detalle de la Columna Buque
    				my $tag = Std::HTMLObject->new();	
    				$tag->setproperty('tipo','celda');
    				$tag->setproperty('name','buque_' . $x_operaciones);
    				$tag->setproperty('clasecss',$estiloCeldaResaltado);
    				$tag->setproperty('content', $content_buque );
    				my $atributos=undef;
    				$tag->setproperty('atributos',$atributos);
    				$listado_html.=$tag->gethtml();    
    				   				        
				    #==== Detalle de la Columna ETA
    				my $tag = Std::HTMLObject->new();	
    				$tag->setproperty('tipo','celda');
    				$tag->setproperty('name','eta_' . $x_operaciones);
    				$tag->setproperty('clasecss',$estiloCeldaResaltado);
    				$tag->setproperty('content', $content_eta );
    				my $atributos=undef;
    				$tag->setproperty('atributos',$atributos);
    				$listado_html.=$tag->gethtml();    
    				   				        
				    #==== Detalle de la Columna Cliente
				    my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','cliente_' . $x_movs);
					if ( $content_cliente eq "SubTotal" ){
							$tag->setproperty('clasecss',$estiloCelda);
					}else{		
							$tag->setproperty('clasecss',$estiloCeldaResaltado);
					}		
				    $tag->setproperty('content',$content_cliente);
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();

                    #==== Detalle de la Columna Comprobante
				    my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','comprobante_' . $x_movs);
				    $tag->setproperty('clasecss',$estiloCelda);
				    $tag->setproperty('content', $content_cbte);
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();

					#==== Detalle de la Columna Fecha
				    my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','fecha_emis_' . $x_movs);
				    $tag->setproperty('clasecss',$estiloCelda);
				    $tag->setproperty('content', $content_fecha );
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Cotizacion
					$Std::Config::debugging_digikol->ShowOnDebug('COTIZACION  xxx' . $content_cotiz . 'xxxx<br>');
					my $content	= "&nbsp";
					if ($content_cotiz > 0.00)
		            {
						$numero = Std::Numero->new($content_cotiz);
						$content = $numero->FormatoNumero('MONEDA');
					}	
					$Std::Config::debugging_digikol->ShowOnDebug('COTIZACION  CONTENT xxx' . $content . 'xxxx<br>');
                    my $tag = Std::HTMLObject->new();	
                    $tag->setproperty('tipo','celda');
                    $tag->setproperty('name','cotiz_' . $x_movs);
                    $tag->setproperty('clasecss',$estiloCeldaNumero);
                    $tag->setproperty('content',$content);
                    my $atributos=undef;
                    $tag->setproperty('atributos',$atributos);
                    $listado_html.=$tag->gethtml();
	
			        #==== Detalle de la Columna Monto en dolares
		            $numero = Std::Numero->new($content_dolares);
		            my $content	= $numero->FormatoNumero('MONEDA');
                    my $tag = Std::HTMLObject->new();	
                    $tag->setproperty('tipo','celda');
                    $tag->setproperty('name','dolares_' . $x_movs);
                    $tag->setproperty('clasecss',$estiloCeldaNumero);
                    $tag->setproperty('content',$content);
                    my $atributos=undef;
                    $tag->setproperty('atributos',$atributos);
                    $listado_html.=$tag->gethtml();
		            
		            
		            #==== Detalle de la Columna Monto en Pesos
		            $numero = Std::Numero->new($content_pesos);
		            my $content	= $numero->FormatoNumero('MONEDA');
    
	        	    my $tag = Std::HTMLObject->new();	
		            $tag->setproperty('tipo','celda');
		            $tag->setproperty('name','pesos_' . $x_movs );
		            $tag->setproperty('clasecss',$estiloCeldaNumero);
		            $tag->setproperty('content',$content);
		            my $atributos=undef;
		            $tag->setproperty('atributos',$atributos);
		            $listado_html.=$tag->gethtml();
        
		
					#==== Detalle de la Columna Vendedor
		               
	        	    my $tag = Std::HTMLObject->new();	
		            $tag->setproperty('tipo','celda');
		            $tag->setproperty('name','vendedor_' . $x_movs );
		            $tag->setproperty('clasecss',$estiloCeldaNumero);
		            $tag->setproperty('content',$content_vendedor);
		            my $atributos=undef;
		            $tag->setproperty('atributos',$atributos);
		            $listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna departamento
        			my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','departamento'); 
				    $tag->setproperty('clasecss',$estiloCelda);
				    $tag->setproperty('content',$content_depto);
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();		
					
		            #==== Detalle de la Columna estado
		        	     
        			my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','estado'); 
				    $tag->setproperty('clasecss',$estiloCelda);
				    $tag->setproperty('content',$estado);
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();	

		            #==== Detalle de la Columna estado
		        	     
        			my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','estado_ope'); 
				    $tag->setproperty('clasecss',$estiloCelda);
				    $tag->setproperty('content',$estado_ope);
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();			            
					
		             
					#==== Detalle de la Columna Acciones
		        	     
        			my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','acciones_' . $x_movs); 
				    $tag->setproperty('clasecss',$estiloCelda);
				    $tag->setproperty('content',$content_acciones);
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();			 	
				     
    	            $listado_html .= "</tr>\n";
			} else {
						# Impresión en excel
				
				$listado_html   .= $sep_registro;
				if ( $content_nro_ope eq "&nbsp" ) {
						$content_nro_ope = " ";
				}
				if ( $content_buque eq "&nbsp" ) {
						$content_buque = " ";
				}
				if ( $content_cliente eq "&nbsp" ) {
						$content_cliente = " ";
				}
				if ( $content_cbte eq "&nbsp" ) {
						$content_cbte = " ";
				}			
				if ( $content_fecha eq "&nbsp" ) {
						$content_fecha = " ";
				}
				if ( $content_cotiz eq "&nbsp" ) {
						$content_cotiz = " ";
				}
				if ( $content_dolares eq "&nbsp" ) {
						$content_dolares = " ";
				}
				if ( $content_pesos eq "&nbsp" ) {
						$content_pesos = " ";
				}	
				$listado_html	.= $content_nro_ope     . $sep_campo;
				$listado_html	.= $content_buque         . $sep_campo;
				$listado_html	.= $content_cliente       . $sep_campo;
				$listado_html	.= $content_cbte          . $sep_campo;
				$listado_html	.= $content_fecha         . $sep_campo;
				$listado_html	.= $content_cotiz         . $sep_campo;
				$numero = Std::Numero->new($content_dolares);
		        my $contentd = $numero->FormatoNumero('decimal');				
				$listado_html	.= $contentd        . $sep_campo;
				$numero = Std::Numero->new($content_pesos);
		        my $contentp = $numero->FormatoNumero('decimal');				
				$listado_html	.= $contentp 		  . $sep_campo;
			}			
        return $listado_html; 
		
}

sub getDescEstadoComprobanteIngles {
	my $estado = shift;

	my $desc_estado = "Unknown";

	if    ( $estado eq 'PEN' ) { $desc_estado = "Pending"; }
	elsif ( $estado eq 'CTA' ) { $desc_estado = "Pending"; }
	elsif ( $estado eq 'IMP' ) { $desc_estado = "Cancelled"; }
	elsif ( $estado eq 'ANU' ) { $desc_estado = "Rejected"; }
	elsif ( $estado eq 'CAN' ) { $desc_estado = "Cancelled"; }
	
	return $desc_estado;
}


sub imprimoListadoMovimientosExcelxCliente{	

	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	my $id_sucursal		= shift;
	
    my $file_name = "MovimientosCliente" .  $$ . ".xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  Genero archivo excel..... ' . $cantoperaciones .  '<br>');
	
	open F_LOG, "> ../../log/MovimientosCliente.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
	    $worksheet->set_column(0, 0, 32);
		 $worksheet->set_column(1, 1, 68);
		$worksheet->set_column(2, 4, 30);
	    $worksheet->set_column(5, 11, 15);
	    $worksheet->set_column(10, 0, 20);
	    $worksheet->set_column(12, 13, 50);

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_price_head = $workbook->add_format();
	    $f_price_head->set_bold();
	    $f_price_head->set_size(12);
	    $f_price_head->set_align('left');
	    $f_price_head->set_num_format('#,##0.00');
		$f_price_head->set_border(2);
		$f_price_head->set_border_color('black');
		$f_price_head->set_bg_color('silver');
		
	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

		# Create a format for the stock price
	    my $formato_texto = $workbook->add_format();
		$formato_texto->set_bold();
	    $formato_texto->set_size(12);
	    $formato_texto->set_align('left');
		$formato_texto->set_border(1);
		$formato_texto->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    ##$f_price->set_num_format('0.00');
		$f_price->set_num_format('#,##0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');

	 	# Create a format for the stock price
	    my $formato_price = $workbook->add_format();
		$formato_price->set_bold();
	    $formato_price->set_size(12);
	    $formato_price->set_align('right');
	    ##$f_price->set_num_format('0.00');
		$formato_price->set_num_format('#,##0.00');
		$formato_price->set_border(1);
		$formato_price->set_border_color('black');
	
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		# Create a format for the stock price
	    my $f_date_head = $workbook->add_format();
	    $f_date_head->set_bold();
	    $f_date_head->set_size(12);
	    $f_date_head->set_align('left');
	    $f_date_head->set_num_format('dd.mm.yyyy');
		$f_date_head->set_border(2);
		$f_date_head->set_border_color('black');
		$f_date_head->set_bg_color('silver');
		
		## Inserto logo de ISA
		
		if ($id_sucursal eq '7'){
			$worksheet->insert_image('C1', $Std::Config::unidad_disco . '/Servidor/isa/public_html/share/grafs/logoNAV.jpg',30,0);
		}else{
			$worksheet->insert_image('C2', $Std::Config::unidad_disco . '/Servidor/isa/public_html/share/grafs/logo_sin_bordes.png',0,0,0,0.95);
		}
		#$worksheet->insert_image('C1', '//isa-agents/datos/SERVIDOR_APACHE/Isa/public_html/share/grafs/logoisa.jpg',30,0);
		
		my $head_line = 1;
		$worksheet->write($head_line, 0, 'DATE: '	   , $header);
		$worksheet->write($head_line, 1,  today->day . '-'. today->month . '-' . today->year  , $f_date_head);
		$head_line += 1;
		$worksheet->write($head_line, 0, 'TOTAL AMOUNT: '		   ,$header);
		$worksheet->write($head_line, 1, $arreglo_listado->[$cantoperaciones]{'amount'}  ,$f_price_head);
		$head_line += 1;
		$worksheet->write($head_line, 0, 'CLIENT: '		   ,$header);
		$worksheet->write($head_line, 1, $arreglo_listado->[0]{'cliente'}  ,$header);
		
		
		
				
		$head_line = $head_line + 7;
		
		$worksheet->write($head_line, 0, 'CLIENT', 		$header);
		$worksheet->write($head_line, 1, 'OPERATION', 		$header);
	    $worksheet->write($head_line, 2, 'VESSEL', 							$header);
	    $worksheet->write($head_line, 3, 'ETA', 							$header);
	    $worksheet->write($head_line, 4, 'INVOICES/ CREDITS / ADVANCES', 	$header);
		$worksheet->write($head_line, 5, 'DATE',							$header);
		$worksheet->write($head_line, 6, 'COTIZ' , 							$header);
		$worksheet->write($head_line, 7, 'USD AMOUNT' , 						$header);
		$worksheet->write($head_line, 8, '$AR AMOUNT' , 						$header);
		$worksheet->write($head_line, 9, 'PORT' , 							$header);
		$worksheet->write($head_line, 10, 'DEPARTMENT' , 						$header);
		$worksheet->write($head_line, 11, 'STATUS' , 						$header);
		$worksheet->write($head_line, 12, 'OP STATUS' , 						$header);
	    
		
		my $rec_line = $head_line + 1;	
		for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
		{
			# Armo Linea
			$worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'cliente'}, 	$formato_texto);

			$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'}, 	$formato_texto);
			$Std::Config::debugging_digikol->ShowOnDebug('  Buque.... ' . $arreglo_listado->[$x_operaciones]{'buque'} .  '<br>');
			if ( $arreglo_listado->[$x_operaciones]{'buque'} eq 'Total'){
				$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'buque'},		$formato_texto);
				$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'eta'},		$formato_texto);
				$worksheet->write($rec_line, 7, $arreglo_listado->[$x_operaciones]{'content_dolares'},   	$formato_price); 
				$worksheet->write($rec_line, 8, $arreglo_listado->[$x_operaciones]{'content_pesos'},   	$formato_price); 
			}else{	
				$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'buque'},		$f_text);
				$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'eta'},		$f_text);
				$worksheet->write($rec_line, 7, $arreglo_listado->[$x_operaciones]{'content_dolares'},   	$f_price); 
				$worksheet->write($rec_line, 8, $arreglo_listado->[$x_operaciones]{'content_pesos'},   	$f_price); 
			}	
			$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'comprobante'}, 	$f_text);
			$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'fecha_emis'},  	$f_date);
			$worksheet->write($rec_line, 6, $arreglo_listado->[$x_operaciones]{'cotiz'},  		$f_price);
			$worksheet->write($rec_line, 9, $arreglo_listado->[$x_operaciones]{'content_vendedor'},  	$f_text);
			$worksheet->write($rec_line, 10, $arreglo_listado->[$x_operaciones]{'departamento'},  		$f_text);
			$worksheet->write($rec_line, 11, $arreglo_listado->[$x_operaciones]{'estado'},  		$f_text);
			$worksheet->write($rec_line, 12, $arreglo_listado->[$x_operaciones]{'estado_ope'},  		$f_text);
			
		
			$rec_line += 1;
		} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
		print F_LOG "============================================================================================\n"; 
		print F_LOG "Fin ImprimoMovimientosxCliente \n"; 
		print F_LOG "============================================================================================\n"; 
		close F_LOG;
		return $file_name;
} # Fin Funcion  Movimientos
 
sub imprimoListadoMovimientosExcel{

	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
    my $file_name = "Movimientos" .  $$ . ".xlsx";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  Genero el archivo en formato excel..... ' . $cantoperaciones .  '<br>');
	
	open F_LOG, "> ../../log/Movimientos.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

		my $workbook  = Excel::Writer::XLSX->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
	    $worksheet->set_column(0, 0, 20);
	    $worksheet->set_column(1, 0, 25);
	    $worksheet->set_column(2, 0, 25);
	    $worksheet->set_column(3, 0, 25);
	    $worksheet->set_column(4, 0, 20);
	    $worksheet->set_column(5, 0, 20);
	    $worksheet->set_column(6, 0, 20);
	    $worksheet->set_column(7, 0, 20);
	    $worksheet->set_column(8, 0, 15);
	    $worksheet->set_column(9, 0, 15);


		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_price_head = $workbook->add_format();
	    $f_price_head->set_bold();
	    $f_price_head->set_size(12);
	    $f_price_head->set_align('left');
	    $f_price_head->set_num_format('#,##0.00');
		$f_price_head->set_border(2);
		$f_price_head->set_border_color('black');
		$f_price_head->set_bg_color('silver');
		
	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

		# Create a format for the stock price
	    my $formato_texto = $workbook->add_format();
		$formato_texto->set_bold();
	    $formato_texto->set_size(12);
	    $formato_texto->set_align('left');
		$formato_texto->set_border(1);
		$formato_texto->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    ##$f_price->set_num_format('0.00');
		$f_price->set_num_format('#,##0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');

	 	# Create a format for the stock price
	    my $formato_price = $workbook->add_format();
		$formato_price->set_bold();
	    $formato_price->set_size(12);
	    $formato_price->set_align('right');
	    ##$f_price->set_num_format('0.00');
		$formato_price->set_num_format('#,##0.00');
		$formato_price->set_border(1);
		$formato_price->set_border_color('black');
	
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		# Create a format for the stock price
	    my $f_date_head = $workbook->add_format();
	    $f_date_head->set_bold();
	    $f_date_head->set_size(12);
	    $f_date_head->set_align('left');
	    $f_date_head->set_num_format('dd.mm.yyyy');
		$f_date_head->set_border(2);
		$f_date_head->set_border_color('black');
		$f_date_head->set_bg_color('silver');
		
		## Inserto logo de ISA
		
		##$worksheet->insert_image('C1', 'E:/Servidor/isa/public_html/share/grafs/logoisa.jpg',30,0);
		#$worksheet->insert_image('C1', '//isa-agents/datos/SERVIDOR_APACHE/Isa/public_html/share/grafs/logoisa.jpg',30,0);
		
		my $head_line = 1;	
		
	    $worksheet->write($head_line, 0, 'Nro. Operacion', 		$header);
	    $worksheet->write($head_line, 1, 'Buque', 				$header);
	    $worksheet->write($head_line, 2, 'Eta', 				$header);
		$worksheet->write($head_line, 3, 'Cliente',				$header);
		$worksheet->write($head_line, 4, 'Comprobante' ,		$header);
		$worksheet->write($head_line, 5, 'Fecha.Emisión	' ,		$header);
		$worksheet->write($head_line, 6, 'Cotización' , 		$header);
		$worksheet->write($head_line, 7, 'Importe.en.Dolares' ,	$header);
		$worksheet->write($head_line, 8, 'Importe.en.Pesos	' , $header);
		$worksheet->write($head_line, 9, 'Puerto', 				$header);
		$worksheet->write($head_line, 10,'Departamento' , 		$header);
		$worksheet->write($head_line, 11, 'Estado' , 			$header);
		$worksheet->write($head_line, 12,'Estado Ope' , 		$header);
	    
		
		my $rec_line = $head_line + 1;	
		for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
		{
			# Armo Linea
			$Std::Config::debugging_digikol->ShowOnDebug('  Buque.... ' . $arreglo_listado->[$x_operaciones]{'buque'} .  '<br>');

			
			$worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'}, 	$formato_texto);
			$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'buque'}, 			$f_text);
			$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'eta'}, 				$f_text);
			$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'cliente'}, 			$f_text);
			$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'comprobante'}, 		$f_text);
			$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'fecha_emis'}, 		$f_date);
			$worksheet->write($rec_line, 6, $arreglo_listado->[$x_operaciones]{'cotiz'},  			$f_price);
			$worksheet->write($rec_line, 7, $arreglo_listado->[$x_operaciones]{'content_dolares'},  $f_price);
			$worksheet->write($rec_line, 8, $arreglo_listado->[$x_operaciones]{'content_pesos'},  	$f_price);
			$worksheet->write($rec_line, 9, $arreglo_listado->[$x_operaciones]{'content_vendedor'}, $f_text);
			$worksheet->write($rec_line, 10, $arreglo_listado->[$x_operaciones]{'departamento'},  		$f_text);
			$worksheet->write($rec_line, 11, $arreglo_listado->[$x_operaciones]{'estado'},  			$f_text);
			$worksheet->write($rec_line, 12, $arreglo_listado->[$x_operaciones]{'estado_ope'},  		$f_text);
			
			$rec_line += 1;
		} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
		print F_LOG "============================================================================================\n"; 
		print F_LOG "Fin ImprimoMovimientosxCliente \n"; 
		print F_LOG "============================================================================================\n"; 
		close F_LOG;
		return $file_name;
} # Fin Funcion  Movimientos
 

1;
