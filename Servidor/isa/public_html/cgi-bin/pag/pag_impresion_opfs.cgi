#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Tango::Config;
use Tango::OC;
use Tango::Recibo;
use Tango::OP;
use Tango::OPF;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Hora;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Ope::Config;
use Ope::Operacion;
use Ope::Buque;
use Ope::Cliente;
use Pag::Config;
use Pag::Propuesta;
use Tango::Preliquidacion;
use Std::HTMLObject;
use Spreadsheet::WriteExcel;
use MIME::QuotedPrint;
use MIME::Base64;
use Date::Simple('date','today','ymd');

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="impresion-opfs";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 					= Std::Parametros->new();
my $action					= $param->getparam("action");
my $tipo_input				= $param->getparam("tipo");
my $cod_comp_input			= $param->getparam("cod_comp");
my $n_comp_input			= $param->getparam("n_comp");
my $id_sucursal_input		= $param->getparam("id_sucursal");


if (!($action))
	{$action = "filtros";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action, $forminput);
 $Std::Config::debugging_digikol->ShowOnDebug('Accion: ' . $action . '<br>');
 
&PresentoPantalla($action, $txt_errores);
	
exit 1;

sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";

	# Pantalla Filtros
	if ($action eq "filtros")
	{
		
						
		# Action que presenta la pantalla de filtros.
		my $tempform = Std::Template->new();
			
		$tempform->setruta($Pag::Config::formfiltrosopfs);
		$tempform->setheaderhtml(0);
		
		my $camposform;
		my $validaciones="";
						
		my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion()); 
		#==== combo sucursal
		my $v_sucursal = $sucursal_aux->armoComboSucursales($usuario->getProperty('id_usuario'), '(1,7,10)');
		$camposform->{'id_sucursal'} .= $v_sucursal->gethtml();
			
		# Nro de OPF
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','n_comp');
		$campoaux->setproperty('value',$forminput->getfield('n_comp'));
		my $atributos=undef;
		$atributos->{'size'}='14';
		$atributos->{'maxlength'}='14';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','decimal');
		$campoaux->setproperty('nulos','S');
		$camposform->{'n_comp'} 	= $campoaux->gethtml();
		$validaciones.= $campoaux->getvalidacionsubmit();
			
		#==== Fecha Desde 
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','fecha_emision_desde');
		$campoaux->setproperty('value','');
		my $atributos=undef;
		$atributos->{'size'}='12';
		$atributos->{'maxlength'}='10';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','fecha');
		$campoaux->setproperty('helper','calendario');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		$camposform->{'fecha_emision_desde'} = $campoaux->gethtml();

		#==== Fecha Hasta
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','fecha_emision_hasta');
		$campoaux->setproperty('value','');
		my $atributos=undef;
		$atributos->{'size'}='12';
		$atributos->{'maxlength'}='10';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','fecha');
		$campoaux->setproperty('helper','calendario');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		$camposform->{'fecha_emision_hasta'} = $campoaux->gethtml();		

		$camposform->{'txt_errores'}	= $txt_errores;			
		my $campoaux = Std::HTMLObject->new();
		$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
				
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','submit');
		$campoaux->setproperty('name','boton');
		$campoaux->setproperty('value','Listar Comprobantes');
		$camposform->{'boton'} 	= $campoaux->gethtml();
								
		$camposform->{'action_form'}	=  $Pag::Config::cgiimpresion_opfs . "?action=listar";
								
		$tempform->setcampos($camposform);
		$pantalla = $tempform->parsear();
			
					
	}
	elsif 
	# Pantalla lista comprobantes.
	($action eq "listar")
	{
		my $resultado =&listoOPFs();	
			
		my $tempform = Std::Template->new();
		$tempform->setruta($Pag::Config::formlistaropfs);
		$tempform->setheaderhtml(0);
				
			my $camposform;
			#==== Texto de Errores
			$camposform->{'txt_errores'}	= "";
			my $validaciones = "";
			
			
							
			$camposform->{'LISTADO_GENERICO'} =$resultado;
				
			#==== Boton Submit
			my $b_volver = "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			$camposform->{'boton'} 	= $b_volver;
						
			#==== Boton Check
			$camposform->{'boton_check'} 	= '';
			#==== Boton Unckeck
			$camposform->{'boton_uncheck'} 	= '';
			#==== Boton Ocultar
			$camposform->{'boton_ocultar'} 	= '';
			#==== Boton Mostrar
			$camposform->{'boton_mostrar'} 	= '';
			#==== Boton Hidden
			$camposform->{'hidden'} 	= '';
										
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
					
			
	}
	#Pantalla que imprime pantalla 2
	elsif ($action eq "imprimir")
		{
		
		 $Std::Config::debugging_digikol->ShowOnDebug('T_COMP: ' . $cod_comp_input . '<br>');
		 $Std::Config::debugging_digikol->ShowOnDebug('N_COMP: ' . $n_comp_input . '<br>');
			my $tempform = Std::Template->new();
			$tempform->setruta($Seg::Config::baseabmgenerico);
			$tempform->setheaderhtml(0);
			
			my $camposform;
			 
			my $opfaux = Tango::OPF->new($conexionbd->conexion(), $id_sucursal_input, $cod_comp_input, $n_comp_input);
			
			$Std::Config::debugging_digikol->ShowOnDebug('LINEA 1: ' . $opfaux->getLineProperty('L_D_H', 1) . '<br>');
			$Std::Config::debugging_digikol->ShowOnDebug('LINEA 2: ' . $opfaux->getLineProperty('L_D_H', 2) . '<br>');

			my $resultado = $opfaux->generoPDFOP();
			
			$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" ;
			
			$pantalla .= $Ope::Config::dirarchivosPropuestas;
			$pantalla .= $resultado.  "\">Click Aquí</a>.";
				
			$camposform->{'botonera'}			= "";
			$camposform->{'detalle_template'}	= $pantalla;
			$camposform->{'txt_errores'}		= "";
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			 
	}		
	else
		{my $pantalla = "Acción Inválida";}
		

	          #===== ARMO PANTALLA

    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
    if ($tipo_input eq "popup")
			{$mensaje->settemplate($Std::Config::templatehelppopup);}
	    	
    $mensaje->setusuario($usuario);
	$mensaje->settitulo('Imprimir OPFs');
	$mensaje->setcuerpo($pantalla);
    $mensaje->mostrar();
	
    return 1;
}


sub armocombosalida{
	my $salida     		= shift;
	my $salida_selected = shift;
	
	if (!$salida_selected)
		{$salida_selected = "EX";}
		
	my $combosalida= Std::ComboOpciones->new($salida,$salida_selected);
	
	$combosalida->addopcion('EX'  ,'EXCEL');
	$combosalida->addopcion('PDF'  ,'PDF');
	
	return $combosalida;
}

sub validoCargaInfo() {
   
	my $cant_comp    = "";
    my $txt_errores  = "";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Valor cant_comp: ' .  $forminput->getfield('hid_cant_comp') .  " <br>");
    $cant_comp =  $forminput->getfield('hid_cant_comp');
	
	# A - Recorrer Cbtes <> a N/C	
	my $t_comp = ""; 
	my $nro_comp = ""; 
	my $clave_comp = ""; 
	my $clave_comp_aplicado = ""; 
	my $arrayComp; 
    $Std::Config::debugging_digikol->ShowOnDebug("Valido CargoInfo array cbtes.<br>");
    for (my $x_registro=1; $x_registro<=$cant_comp; $x_registro++) {
		$t_comp  = $forminput->getfield('hid_t_comp2_' . $x_registro); 
		$nro_comp  = $forminput->getfield('hid_n_comp2_' . $x_registro); 
		$clave_comp = $t_comp . "_" . $nro_comp ; 
		$Std::Config::debugging_digikol->ShowOnDebug("TCOMP: " . $t_comp . "<br>");
		if ($t_comp ne 'N/C' ) {
				$arrayComp->{$clave_comp} = $forminput->getfield('hid_total2_' . $x_registro); 
		}
	}	 
	
    $Std::Config::debugging_digikol->ShowOnDebug("Valido CargoInfo . recorro N/C.<br>");
	$txt_errores  = ""; 
	my $rec_error = ""; 
    for (my $x_registro=1; $x_registro<=$cant_comp; $x_registro++) {
        $rec_error = ""; 
		$Std::Config::debugging_digikol->ShowOnDebug('Valor CargoInfo reg: ' .  $x_registro .  " <br>");
		$t_comp  = $forminput->getfield('hid_t_comp2_' . $x_registro); 
		$nro_comp  = $forminput->getfield('hid_n_comp2_' . $x_registro); 		
		if ($t_comp eq 'N/C' ) {
			$clave_comp_aplicado = $forminput->getfield('cbte_aplicado_' . $x_registro); 

			$Std::Config::debugging_digikol->ShowOnDebug('Valor CargoInfo clave_comp_aplicado: ' .  $clave_comp_aplicado  .  " <br>");
			$Std::Config::debugging_digikol->ShowOnDebug('Valor CargoInfo Valor clave_comp_aplicado: ' .  $arrayComp->{$clave_comp_aplicado}  .  " <br>");

			# Valido que no este vacio el campo aplicar
			if ( ! $clave_comp_aplicado  ) {
				$rec_error  .= "No se selecciono un comprobante a aplicar para la N/C:" 
				             . $nro_comp 
							 . "<br>"; 
			}
			 
			if ( ! $rec_error ) {
				# Resto el remanente del array de la transaccion
				$arrayComp->{$clave_comp_aplicado} = $arrayComp->{$clave_comp_aplicado} 
										  - $forminput->getfield('hid_total2_' . $x_registro); 

				# Valido que no sea mayor que la transaccion
				if ( $arrayComp->{$clave_comp_aplicado} < 0 ) {
					$rec_error .= "El monto de " . $clave_comp_aplicado 
								  . " (valor remanente " . $arrayComp->{$clave_comp_aplicado}
								  . " )  esta siendo sobre aplicado por " . $t_comp . " " . $nro_comp  
								  . "<br>"
								 ;
				}
			}
			$txt_errores .= $rec_error; 
		}
		# VALIDO LA BASE IMPONIBLE DE IB
		my $importene = $forminput->getfield('hid_importene2_' . $x_registro) ; 
		my $importeex = $forminput->getfield('hid_importeex2_' . $x_registro) ; 
		my $importeib = $forminput->getfield('importe_imponible_ib2_' . $x_registro); 
			
		if ( (  sprintf("%.2f", $importene + $importeex )) < $importeib) { 
			$txt_errores .= "El monto imponible de IB " . $importeib 
								  . " no debe superar el importe imponible de comprobante " . ( $importene + $importeex )
								  . "<br>"; 		
		} 
		
	}	 

	if (  !$forminput->getfield('cotizacion') || $forminput->getfield('cotizacion') eq '0.00')
	{
			$txt_errores .="<br> Se debe cargar la cotización. <br>";
	}
	return ( $txt_errores);
	 
}


sub validoSeleccion() {

	my $cod_provee 		= "";
	my $nombre_provee 	= "";
	my $moneda			= "";
	
	my $x_registro = -1;
    	
    my $comps_paraop    = "";
    my $txt_errores     = "";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Valor SELECTCOMP: ' .  $forminput->getfield('selectcomp') .  " <br>");
    $comps_paraop =  $forminput->getfield('selectcomp');
	
	## Valida que se haya seleccionado al menos un comprobante.
	if ( $comps_paraop eq '')
	{
		$txt_errores = "No se ha seleccionado ningún comprobante.";
		return $txt_errores; 
	}		
	## Valido de la selección realizada.
    foreach $x_registro (split(',', $comps_paraop)) {
        $Std::Config::debugging_digikol->ShowOnDebug('Valor Registro Checkbox ' .  $x_registro .  " <br>");
		if ( ! $cod_provee ) {
			$cod_provee         = $forminput->getfield('hid_cod_provee_' . $x_registro);
			$nombre_provee         = $forminput->getfield('hid_nombre_provee_' . $x_registro);
		}
		# 2013-10-08 Error de validacion de moneda estaba ! moneda  
		# y como 0 = dolar daba como valida volvia a pisarlo
		if ( $moneda eq "" ) {
			$moneda         	= $forminput->getfield('hid_moneda_' . $x_registro);
		}
		# Valido que los comprobantes sean del mismo proveedor.
		if ( $cod_provee ne $forminput->getfield('hid_cod_provee_' . $x_registro) ) {
			$txt_errores = "Se seleccionaron comprobantes de mas de un proveedor.";
			return $txt_errores; 
		}
		
		# Valido que los comprobantes sean de la misma moneda
		if ( $moneda ne $forminput->getfield('hid_moneda_' . $x_registro) ) {
			$txt_errores = "Se seleccionaron comprobantes de distinta moneda.";
			return $txt_errores; 
		}
		if ( $forminput->getfield('hid_t_comp_' . $x_registro) eq 'PRO' || 
				$forminput->getfield('hid_t_comp_' . $x_registro) eq 'PRC' ||
				$forminput->getfield('hid_t_comp_' . $x_registro) eq 'O/P' )
		{
			$txt_errores = "El comprobante " . $forminput->getfield('hid_t_comp_' . $x_registro) . " no puede ser asociado a una O/P";
			return $txt_errores; 
		}
	}	 
	
	if (  !$forminput->getfield('cotizacion') || $forminput->getfield('cotizacion') eq '0.00')
	{
			$txt_errores .="<br> Se debe cargar la cotización. <br>";
	}
	return ( $txt_errores, $cod_provee , $nombre_provee , $moneda);
	 
}


sub ValidoInput() {
	my $conexiondb		= shift; 
	my $nextaction		= shift;
	my $forminput		= shift;

	 $Std::Config::debugging_digikol->ShowOnDebug('FORMNAME: ' . $forminput->getfield('formname') . '<br>');
	my $txt_errores="";
	
	if ($nextaction eq "alta")
	{
	 $nextaction = 'alta';
	 return $action, $txt_errores;
	}elsif ($nextaction eq "listar")
		{
			if ( $forminput->getfield('tipocomp') eq 'PL' && $forminput->getfield('impresion') eq 'F' && $forminput->getfield('tipo_filtro') ne 'F'){
				$nextaction = 'filtrarops';
				return $nextaction, $txt_errores;
			}	
		}

   return $nextaction, $txt_errores;
}


sub listoOPFs {
		
	my $pantalla = ""; 
	my $fechaaux = Std::Fecha->new();
	
	my $empresa; 
	
	my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(), $forminput->getfield('id_sucursal'));

	if ($forminput->getfield('id_sucursal') eq '1'){
		$empresa 	= 'IsaAR';
	}elsif ($forminput->getfield('id_sucursal') eq '7'){
		$empresa = 'Navijet';
	}elsif ($forminput->getfield('id_sucursal') eq '10'){
		$empresa = 'Cruising';
	}
	
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" mov.COD_COMP, ";
	$queryst.=" mov.N_COMP, ";
	$queryst.= $fechaaux->getSqlServerSelect('mov.FECHA_EMIS', 'FECHA_EMIS') . ", ";
	$queryst.=" mov.COTIZACION	, ";
	$queryst.=" mov.TOTAL_IMPORTE_CTE, ";
	$queryst.=" mov.TOTAL_IMPORTE_EXT ";
	$queryst.="FROM " . $sucursal_aux->getProperty('dblink') . 	$Tango::Config::tablates_cabmov ." mov " ;
	$queryst.="WHERE 1 = 1 ";
	$queryst.=" AND mov.COD_COMP = 'OPF' ";
	
	if ($forminput->getfield('n_comp') ne "")
	{
		 my $numero_actual = Std::Numero->new($forminput->getfield('n_comp'));
		 $queryst.="  AND mov.N_COMP = '" . " " . $numero_actual->CerosIzquierda(12) . "' ";
	 }
    if ($forminput->getfield('fecha_emision_desde') ne "")
		 {
			  my $fecha_desde= Std::Fecha->new($forminput->getfield('fecha_emision_desde'));
			  if ($fecha_desde->esValida())
				 	 {$queryst.="  AND mov.FECHA_EMIS >= '" . $fecha_desde->getFecha('DB') . "' ";}			
		 }

	 if ($forminput->getfield('fecha_emision_hasta') ne "")
		 {
			  my $fecha_hasta= Std::Fecha->new($forminput->getfield('fecha_emision_hasta'));
			  if ($fecha_hasta->esValida())
				 	 {$queryst.="  AND mov.FECHA_EMIS <= '" . $fecha_hasta->getFecha('DB') . "' ";}			
		 }
    
	$queryst.=" ORDER BY mov.N_COMP, mov.FECHA_EMIS ";
	
	## saqué el sector del orden porque era quedaban desordenados los comprobantes.
	$Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst .  " <br>");	
	my $querycomprobantes	= Std::Query->new($conexionbd->conexion());
	$querycomprobantes->querymultiple($queryst);
	my $arreglocomprobantes	= $querycomprobantes->getfilas();		   
	my $cantcomprobantes		= $querycomprobantes->getcantfilas();

	my $listado_html	="";
	$listado_html .= "<p>Empresa: ".$empresa."</p>";
	$listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";
	$listado_html .= "<tr>\n";
		
	#==== Header de la Columna T_COMP
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_t_comp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Tipo Comp.');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna N_COMP
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_n_comp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nro. Comp.');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
	#==== Header de la Columna Fecha Emisión
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha_emisio');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fec.Emisión');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

		
	#==== Header de la Columna Importe Moneda Cte.
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_importe_Cte');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Importe Cte.');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

		
	#==== Header de la Columna Moneda Ext.
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_importe_ext');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Importe Ext.');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
		
	#==== Header de la Columna Cotización
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cotizacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Cotización');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();


		
	$listado_html .= "</tr>\n";
	
	my $arreglo_listado; 
	my $ind_ope = 0;
    for (my $x_comprobantes=0; $x_comprobantes<$cantcomprobantes; $x_comprobantes++)
	 {

		$listado_html .= "<tr>\n";
		#==== Detalle de la Columna T_COMP
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','t_comp_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'COD_COMP'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			
		#==== N_COMP
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','n_comp' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'N_COMP'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
						
		#==== Detalle de la Columna Fecha Emision
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fecha_emis' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'FECHA_EMIS'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
		#==== Detalle de la Columna Total importe cte
		my $content="";
		my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'TOTAL_IMPORTE_CTE'});
		$content=$numero->FormatoNumero('MONEDA',2);
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_importe_cte_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();


		#==== Detalle de la Columna Total importe Ext
		my $content="";
		my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'TOTAL_IMPORTE_EXT'});
		$content=$numero->FormatoNumero('MONEDA',2);
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_importe_ext_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
		#==== Detalle de la Columna Cotizacion
		
		my $content="";
		my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'COTIZACION'});
		$content=$numero->FormatoNumero('MONEDA',3);
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','cotizacion_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Acciones
		my $opfaux		= Tango::OPF->new($conexionbd->conexion(), $forminput->getfield('id_sucursal') , 
											$arreglocomprobantes->[$x_comprobantes]{'COD_COMP'},
											$arreglocomprobantes->[$x_comprobantes]{'N_COMP'});
			
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$opfaux->getBotonera());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml(); 
		$listado_html .= "</tr>\n";		
		
				
	 } ## For de comprobantes.

    

	if ($cantcomprobantes == 0)
		{$pantalla = "No hay comprobantes.";}
	else
		{
			$listado_html .= "</table>\n";
			$pantalla = $listado_html;
		}
			

	return $pantalla;
}




sub armoboton {
	my $txtdelboton = shift;
	my $accionespecial = shift;
	
	my $botoncompleto;
	
	if ($accionespecial eq 'BACK')
		{$botoncompleto="<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";}
	elsif ($accionespecial eq 'CLOSE')
		{$botoncompleto="<input type=\"button\" onclick=\"javascript:window.close()\" name=\"boton\" value=\"Cerrar\" class=\"botonform\">";}
	else
		{$botoncompleto="<input type=\"submit\" name=\"boton\" value=\"$txtdelboton\" class=\"botonform\">";}
	
	return $botoncompleto;
}

1;
